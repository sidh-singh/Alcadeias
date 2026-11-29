"""
Port B (the oracle) of KivancOzbilgic's AlphaTrend, ``tests/tradeiq3_oracle_at.py`` (TradeIQ study 4; the
specification is ``backtest_results/tradeiq_supertrend/survey/spec_alphatrend.md``).

0. The contract: the signature and its defaults, ``KEYS`` and the dtypes, the refusals, the inputs left alone, short
   series, the sources of L9, and the oracle's imports (the standard library and numpy only).
1. Pine's built-ins equal study 1's verified helpers bit for bit (spec section 3): ``tr`` is ``tradeiq_ind.
   true_range`` with bar 0 set to na, ``atr`` its ``tradeiq_ind.sma``, ``rsi`` is ``tradeiq_ind.rsi``, the MFI's sums
   are ``tradeiq_ind.math_sum``, ``at2`` is ``tradeiq_ind.hist`` and the crosses are ``tradeiq_ind.crossover`` /
   ``crossunder`` / ``cross``. The MFI, new in the house, also equals an exact rational one to rounding. The call
   sites work on their own.
2. The spec's eight hand tests (section 10), on bars built by hand with the arithmetic stated. Most of them run on
   one hand-built path of 156 bars (``scenario_w``), every value of which is derived in its docstring: the zero line,
   the ratchet, a repeated raw buy, the w = v + 1 and w = v + 2 cases, the labels and both alarms.
3. One test per trap of the spec's section 9 (21 rows), named after it. Where a wrong reading is easy to write, the
   reading's keyword is shown to give another value.
4. The invariants, a vectorised formulation of every key (equal bit for bit, also with other inputs), the closed forms
   of the labels and the alarms (on random lines driving the signal stage, and on random walks), and the sharpness
   check of the spec's section 10: each deliberate break changes the outputs.
5. Truncation invariance: the outputs up to bar T are unchanged when the bars after T are removed or changed.
6. Real bars (skipped when the tick store is absent): gold and BTC 1H / 4H / 1D through study 4's shim,
   ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars(tf)`` (PREREG 3.3, 5.6); gold with its
   tick volume, BTC with the Binance volume of the klines load3 sets (``Context3.volume``, PREREG 2.3) and with its
   tick volume (the sensitivity of the spec's section 7); the RSI switch (AT-R) on both. Nothing at or after
   2026-11-13 00:00 UTC is loaded. Indicator values and event counts only. One symbol's M1 bars are in memory at a
   time. The checks over the whole span are structural (the vectorised formulation, the invariants, the first
   values, a cut inside ``dv``) and report pass or fail only (``check``, ``real_bar_test``); every count and
   threshold that depends on the data is taken on ``dv`` (PREREG 3.4; 11, item 9).

Port A (``backtesting/research/tradeiq3_ind_at.py``) is not imported, and its code was not read (only its docstring's
contract, for the KEYS names and dtypes); the two are compared later, in ``tests/test_tradeiq3_ind_at.py``.

Real bars are opt-in (PREREG 3.6, the agents' lock for memory-heavy jobs): without TRADEIQ3_REAL_PORTS=1
every real-bar test skips in the ``real`` fixture, before the store is touched. The reconciliation of record,
or any rerun of it, goes through heavy.sh:

    zsh <scratchpad>/study4/ports/heavy.sh env TRADEIQ3_REAL_PORTS=1 \\
        python3 -m pytest -q tests/test_tradeiq3_ind_at_b.py
"""

from __future__ import annotations

import ast
import functools
import inspect
import math
import os
import sys
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pytest

from backtesting.data import store
from backtesting.research import tradeiq3_market as T3
from backtesting.research import tradeiq_ind as I

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradeiq3_oracle_at as O  # noqa: E402

nan = math.nan
FLOATS = O.FLOAT_KEYS
BOOLS = O.BOOL_KEYS
INTS = O.INT64_KEYS
ALTERNATIVES = [(k, v) for k, vals in O.READINGS.items() for v in vals[1:]]
# the first bar with a value, default inputs (spec sections 4-5)
FIRST = dict(tr=1, atr=14, upT=14, downT=14, tp=0, upper=13, lower=13, mfi=13, at=14, at2=16)


# ───────────────────────────── helpers ─────────────────────────────

def walk(n, seed, p0=1500.0, vol=2.0, vmax=1000, df=None):
    """A random walk with wicks and random integer volumes (gold-like for p0 = 1500, BTC-like for p0 = 30000 and
    vol = 100); ``df``: Student-t increments (fat tails)."""
    rng = np.random.default_rng(seed)
    inc = rng.normal(0.0, vol, n) if df is None else rng.standard_t(df, n) * vol
    c = p0 + np.cumsum(inc)
    o = np.r_[p0, c[:-1]]
    h = np.maximum(o, c) + rng.uniform(0.0, vol, n)
    l = np.minimum(o, c) - rng.uniform(0.0, vol, n)
    v = rng.integers(1, vmax, n).astype(np.float64)
    return o, h, l, c, v


def from_close(c, w=3.5, v=1.0):
    """Bars from closes: open = the previous close (the first bar opens at its close), high / low = close +- w. With
    w = 3.5 and moves of at most 3.5 a bar every true range from bar 1 is exactly 7 (max(7, |d + 3.5|, |d - 3.5|)),
    so the SMA ATR is exactly 7 (14 x 0.5) from bar 14, upT = close - 10.5 and downT = close + 10.5; hlc3 is the close
    exactly ((c + 3.5) + (c - 3.5) = 2c, + c = 3c, / 3 = c). A constant volume unless an array is given."""
    c = np.asarray(c, np.float64)
    vv = np.full(c.size, float(v)) if np.isscalar(v) else np.asarray(v, np.float64)
    return np.r_[c[0], c[:-1]], c + w, c - w, c.copy(), vv


def same(a, b) -> bool:
    """Equal dtypes and shapes, and equal values (NaN equal to NaN)."""
    a, b = np.asarray(a), np.asarray(b)
    if a.dtype != b.dtype or a.shape != b.shape:
        return False
    if a.dtype.kind == "f":
        return bool(np.array_equal(a, b, equal_nan=True))
    return bool(np.array_equal(a, b))


def bits(a, b) -> bool:
    """Equal bit for bit, the sign of zero included (NaN where NaN)."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    if a.shape != b.shape or not np.array_equal(np.isnan(a), np.isnan(b)):
        return False
    ok = ~np.isnan(a)
    return bool(np.array_equal(a[ok].view(np.int64), b[ok].view(np.int64)))


def changed(r1, r2, keys=O.KEYS):
    return [k for k in keys if not same(r1[k], r2[k])]


def first_value(x) -> int:
    f = np.flatnonzero(~np.isnan(x))
    return int(f[0]) if f.size else -1


def bars_of(x):
    return np.flatnonzero(x).tolist()


def barssince_np(cond):
    """``ta.barssince``: t - (the latest event bar <= t), -1 (na) before the first event."""
    cond = np.asarray(cond, bool)
    idx = np.arange(cond.size)
    last = np.maximum.accumulate(np.where(cond, idx, -1)) if cond.size else np.zeros(0, np.int64)
    return np.where(last >= 0, idx - last, -1).astype(np.int64)


def lag(x, fill):
    x = np.asarray(x)
    return np.r_[np.array([fill], dtype=x.dtype), x[:-1]] if x.size else x.copy()


def gt_na(a, b):
    return (a >= 0) & (b >= 0) & (a > b)


def np_at(o, h, l, c, v=None, coeff=1.0, ap=14, novolumedata=False, src=None, showsignalsk=True):
    """A vectorised formulation of every key: study 1's helpers for the true range, the SMA, the RSI, the sums, the
    history and the crosses; numpy for the rest; a plain loop (max / min) for the line; ``barssince_np`` for the
    counters. The arithmetic order is the oracle's, so the two agree bit for bit."""
    o, h, l, c = (np.asarray(x, np.float64) for x in (o, h, l, c))
    n = c.size
    tr = I.true_range(h, l, c)
    if n:
        tr[0] = nan                                          # ta.tr = ta.tr(false)
    atr = I.sma(tr, ap)
    upT = l - atr * coeff
    downT = h + atr * coeff
    tp = (h + l + c) / 3
    none = np.full(n, nan)
    if novolumedata:
        rsi = I.rsi(c if src is None else np.asarray(src, np.float64), ap)
        upper = lower = mfi = none
        osc = rsi
    else:
        v = np.asarray(v, np.float64)
        dtp = I.change(tp)
        with np.errstate(invalid="ignore"):
            fu = v * np.where(dtp <= 0.0, 0.0, tp)
            fd = v * np.where(dtp >= 0.0, 0.0, tp)
        upper, lower = I.math_sum(fu, ap), I.math_sum(fd, ap)
        with np.errstate(divide="ignore", invalid="ignore"):
            mfi = 100.0 - (100.0 / (1.0 + upper / lower))
        rsi = none
        osc = mfi
    with np.errstate(invalid="ignore"):
        up_mode = osc >= 50.0
    line = np.full(n, nan)
    prev = nan
    for t in range(n):
        p = 0.0 if math.isnan(prev) else prev
        x = upT[t] if up_mode[t] else downT[t]
        if not math.isnan(x):
            line[t] = max(x, p) if up_mode[t] else min(x, p)
        prev = line[t]
    at2 = I.hist(line, 2)
    a1, a3 = I.hist(line, 1), I.hist(line, 3)
    with np.errstate(invalid="ignore"):
        color = np.where(line > at2, 1, np.where(line < at2, -1, np.where(a1 > a3, 1, -1))).astype(np.int8)
    if n >= 1 and np.isfinite(line).any():
        raw_buy, raw_sell = I.crossover(line, at2), I.crossunder(line, at2)
        pc, co, cu = I.cross(c, line), I.crossover(l, line), I.crossunder(h, line)
        c1, l1, h1 = I.hist(c, 1), I.hist(l, 1), I.hist(h, 1)
        pca, coa, cua = I.cross(c1, a1), I.crossover(l1, a1), I.crossunder(h1, a1)
    else:
        raw_buy = raw_sell = pc = co = cu = pca = coa = cua = np.zeros(n, bool)
    K1, K2 = barssince_np(raw_buy), barssince_np(raw_sell)
    O1, O2 = lag(K1, -1), lag(K2, -1)
    pot_b, pot_s = raw_buy & gt_na(O1, K2), raw_sell & gt_na(O2, K1)
    conf_b = lag(raw_buy, False) & gt_na(lag(O1, -1), K2)
    conf_s = lag(raw_sell, False) & gt_na(lag(O2, -1), K1)
    return dict(tr=tr, atr=atr, upT=upT, downT=downT, tp=tp, upper=upper, lower=lower, mfi=mfi, rsi=rsi,
                up_mode=up_mode, at=line, at2=at2, color=color, raw_buy=raw_buy, raw_sell=raw_sell, K1=K1, K2=K2,
                O1=O1, O2=O2, BUY=pot_b & bool(showsignalsk), SELL=pot_s & bool(showsignalsk), potential_buy=pot_b,
                potential_sell=pot_s, confirmed_buy=conf_b, confirmed_sell=conf_s, price_cross=pc, candle_over=co,
                candle_under=cu, price_cross_after=pca, candle_over_after=coa, candle_under_after=cua)


def labels_closed_form(raw_buy, raw_sell, gap=2):
    """Spec step 9: BUY at a raw buy t when the latest raw buy v BEFORE t and the latest raw sell w UP TO t exist and
    w >= v + gap (gap 2 the script; 1 the "last_other" reading). SELL mirrors it."""
    n = len(raw_buy)
    B, S = np.zeros(n, bool), np.zeros(n, bool)
    last_b = last_s = None
    for t in range(n):
        if raw_buy[t]:
            B[t] = last_b is not None and last_s is not None and last_s >= last_b + gap
        if raw_sell[t]:
            S[t] = last_s is not None and last_b is not None and last_b >= last_s + gap
        if raw_buy[t]:
            last_b = t
        if raw_sell[t]:
            last_s = t
    return B, S


def confirmed_closed_form(raw_buy, raw_sell):
    """Spec step 10: Confirmed BUY at t: a raw buy at t - 1; v = the latest raw buy before t - 1 exists; and either a
    raw sell at t and v < t - 2, or no raw sell at t, w = the latest raw sell up to t exists and w >= v + 3."""
    n = len(raw_buy)
    out = []
    for this, other in ((raw_buy, raw_sell), (raw_sell, raw_buy)):
        conf = np.zeros(n, bool)
        for t in range(1, n):
            if not this[t - 1]:
                continue
            prev = np.flatnonzero(this[:t - 1])
            if not prev.size:
                continue
            v = int(prev[-1])
            if other[t]:
                conf[t] = v < t - 2
            else:
                ws = np.flatnonzero(other[:t + 1])
                conf[t] = bool(ws.size) and int(ws[-1]) >= v + 3
        out.append(conf)
    return out[0], out[1]


def drive(line, close=None, low=None, high=None, **kw):
    """The signal stage (L17-L51) on a hand-made line: one ``Signals.step`` per bar, the int keys with -1 for na."""
    n = len(line)
    nanv = [nan] * n
    close = nanv if close is None else close
    low = nanv if low is None else low
    high = nanv if high is None else high
    sig = O.Signals(**kw)
    rows = [sig.step(float(line[t]), float(close[t]), float(low[t]), float(high[t])) for t in range(n)]
    out = {}
    for k in rows[0]:
        vals = [row[k] for row in rows]
        if k in INTS:
            out[k] = np.array([-1 if x is None else x for x in vals], np.int64)
        elif k in ("at2", "label_buy", "label_sell"):
            out[k] = np.array(vals, np.float64)
        elif k == "color":
            out[k] = np.array(vals, np.int8)
        else:
            out[k] = np.array(vals, bool)
    return out


def steps_line(levels, n):
    """A piecewise-constant line: NaN on bars 0-13, then ``levels`` = {first bar: level, ...} held to the next key."""
    line = np.full(n, nan)
    keys = sorted(levels)
    for i, b in enumerate(keys):
        e = keys[i + 1] if i + 1 < len(keys) else n
        line[b:e] = levels[b]
    return line


def random_line(n, seed):
    """A random line for the signal stage: NaN for a random warm-up, then integer steps in -3 .. 3 (half the bars
    flat), so ties and every spacing of raw signals occur."""
    rng = np.random.default_rng(seed)
    w = int(rng.integers(0, 20))
    steps = np.where(rng.random(n) < 0.5, 0, rng.integers(-3, 4, n))
    line = 100.0 + np.cumsum(steps).astype(np.float64)
    line[:w] = nan
    return line


def check_invariants(r, showsignalsk=True):
    """The relations of L15-L41 on any bars and inputs (default readings)."""
    up, at_, p = r["up_mode"], r["at"], np.r_[0.0, np.nan_to_num(r["at"][:-1], nan=0.0)]
    ok = ~np.isnan(at_)
    # the line: max(upT, p) in up mode, min(downT, p) in down mode, where it exists
    with np.errstate(invalid="ignore"):
        want = np.where(up, np.maximum(r["upT"], p), np.minimum(r["downT"], p))
    assert same(at_[ok], want[ok])
    assert np.array_equal(ok, ~np.isnan(r["atr"]))
    d = np.diff(at_)
    with np.errstate(invalid="ignore"):
        assert not np.any((d < 0) & up[1:]) and not np.any((d > 0) & ~up[1:])     # the ratchet
    assert not np.any(r["raw_buy"] & r["raw_sell"])
    assert np.array_equal(r["O1"], lag(r["K1"], -1)) and np.array_equal(r["O2"], lag(r["K2"], -1))
    assert np.all(r["K1"][r["raw_buy"]] == 0) and np.all(r["K2"][r["raw_sell"]] == 0)
    B, S = labels_closed_form(r["raw_buy"], r["raw_sell"])
    assert np.array_equal(r["potential_buy"], B) and np.array_equal(r["potential_sell"], S)
    assert np.array_equal(r["BUY"], B & showsignalsk) and np.array_equal(r["SELL"], S & showsignalsk)
    cb, cs = confirmed_closed_form(r["raw_buy"], r["raw_sell"])
    assert np.array_equal(r["confirmed_buy"], cb) and np.array_equal(r["confirmed_sell"], cs)
    for k in ("price_cross", "candle_over", "candle_under"):
        assert np.array_equal(r[k + "_after"], lag(r[k], False)), k
    assert set(np.unique(r["color"])) <= {-1, 1}


# ───────────────────────────── the hand-built path (hand tests 1-6) ─────────────────────────────

GAPS_W = (78, 129)
VOL_W = {20: 1e3, 31: 1e6, 45: 1e6, 56: 1e9, 70: 1e6, 78: 1e9, 92: 1e6, 106: 1e6, 120: 1e6, 129: 1e9, 143: 1e6}
RAW_BUY_W = [20, 30, 52, 77, 100, 127, 151]
RAW_SELL_W = [38, 63, 78, 113, 129]
BUY_W = [52, 77, 127, 151]
SELL_W = [63, 78, 113, 129]
CONF_BUY_W = [53, 78, 128]
CONF_SELL_W = [64, 79, 114, 130]
UP_W = [(20, 30), (45, 55), (70, 77), (92, 105), (120, 128), (143, 155)]       # up-mode stretches from bar 14


def closes_w():
    """The closes of ``scenario_w`` (156 bars): integer or half-integer, moves of at most 3 a bar except the two gaps
    of -24.5 at bars 78 and 129."""
    c = np.empty(156)
    c[0:20] = 1000.0 - np.arange(20)                        # 1000 .. 981, falling
    c[20:26] = 982.0 + np.arange(6)                         # 982 .. 987
    c[26:31] = (986.0, 985.0, 986.0, 987.0, 988.0)
    c[31:45] = 985.0 - 3 * np.arange(14)                    # 985 .. 946
    c[45:56] = 947.0 + 3 * np.arange(11)                    # 947 .. 977
    c[56:70] = 974.0 - 3 * np.arange(14)                    # 974 .. 935
    c[70:78] = 936.0 + 3 * np.arange(8)                     # 936 .. 957
    c[78] = 932.5                                           # the first gap: -24.5
    c[79:92] = 931.5 - np.arange(13)                        # 931.5 .. 919.5
    c[92:106] = 920.5 + 3 * np.arange(14)                   # 920.5 .. 959.5
    c[106:120] = 956.5 - 3 * np.arange(14)                  # 956.5 .. 917.5
    c[120:128] = 918.5 + 3 * np.arange(8)                   # 918.5 .. 939.5
    c[128] = 939.5                                          # flat
    c[129] = 915.0                                          # the second gap: -24.5
    c[130:143] = 914.0 - np.arange(13)                      # 914 .. 902
    c[143:156] = 903.0 + 3 * np.arange(13)                  # 903 .. 939
    return c


def scenario_w():
    """The hand-built path of 156 bars: ``from_close(closes_w(), 3.5)`` with volume 1 except the decisive bars of
    ``VOL_W``. Every value below follows from the arithmetic stated; the tests compare the oracle with it.

    * The true range is NaN on bar 0, 7 on every other bar but the gaps (bar 78: max(7, |936 - 957|, |929 - 957|) =
      28; bar 129: max(7, |918.5 - 939.5|, |911.5 - 939.5|) = 28). The SMA ATR is 7 from bar 14 (14 x 0.5, exact), and
      8.5 on bars 78-91 and 129-142 (13 x 0.5 + 2, exact): the gap's 28 sits in the window for 14 bars.
    * hlc3 = the close. The mode: bars 14-19 see only falling closes (upper = 0 < lower: MFI 0, down). Each decisive
      bar's flow dominates every window it is in: bar 20 rises with 1000 x 982 = 982,000 against at most 13 falling
      flows of about 1,000 (MFI 98.71 on bar 20, up); bar 31 falls with 1e6 x 985 (MFI 0.10, down); and so on. So
      the mode is up on ``UP_W`` (bars 20-30, 45-55, 70-77, 92-105, 120-128, 143-155) and down on bars 14-19, 31-44,
      56-69, 78-91, 106-119 and 129-142.
    * The line, with upT = close - 10.5 and downT = close + 10.5 (close - 3.5 - 8.5 / close + 3.5 + 8.5 on the 8.5
      stretches), max(upT, p) in up mode, min(downT, p) in down mode:
      - 14-19: 0.0 (down mode, p = 0, downT > 0: the zero line); 20: 971.5 (the jump to upT = 982 - 10.5);
      - 21-25: close - 10.5 (972.5 .. 976.5); 26-29: 976.5 (upT 975.5, 974.5, 975.5, then 976.5, a tie); 30: 977.5;
      - 31-37: 977.5 (down; downT 995.5 .. 980.5, then 977.5 on bar 37, a tie); 38-44: close + 10.5 (974.5 .. 956.5);
      - 45-51: 956.5 (up; upT 936.5 .. 954.5); 52-55: close - 10.5 (957.5 .. 966.5);
      - 56-62: 966.5 (down; downT 984.5 .. 969.5, then 966.5, a tie); 63-69: close + 10.5 (963.5 .. 945.5);
      - 70-76: 945.5 (up; upT 925.5 .. 943.5); 77: 946.5;
      - 78: 944.5 (down; downT = 936 + 8.5); 79-91: 944.5 - (t - 78) (downT = close + 12: 943.5 .. 931.5);
      - 92-99: 931.5 (up; the ATR is 7 again: upT 910 .. 931); 100: 934; 101-105: close - 10.5 (937 .. 949);
      - 106-112: 949 (down; downT 967 .. 952, then 949, a tie); 113-119: close + 10.5 (946 .. 928);
      - 120-126: 928 (up; upT 908 .. 926); 127: 929; 128: 929 (the flat close: upT 929, a tie);
      - 129: 927 (down; downT = 918.5 + 8.5); 130-142: 927 - (t - 129) (926 .. 914);
      - 143-150: 914 (up; upT 892.5 .. 913.5); 151-155: close - 10.5 (916.5 .. 928.5).
    * Raw buys (at > at[2], at[1] <= at[3]): ``RAW_BUY_W`` = 20 (0 <= 0 on 19 / 17), 30, 52, 77, 100, 127, 151, each
      the first rising bar after a flat stretch. Raw sells: ``RAW_SELL_W`` = 38, 63, 78, 113, 129. Bar 78 sells one bar
      after the raw buy of 77 (944.5 < at[76] = 945.5 and at[77] = 946.5 >= at[75] = 945.5): w = v + 1. Bar 129 sells
      two bars after the raw buy of 127 (927 < 929 and at[128] = 929 >= at[126] = 928): w = v + 2.
    * Labels (step 9: w >= v + 2): ``BUY_W`` = 52 (v 30, w 38), 77 (52, 63), 127 (100, 113), 151 (127, 129): not 20
      or 30 (no earlier buy / no sell yet), not 100 (v = 77, w = 78 = v + 1). ``SELL_W`` = 63, 78, 113, 129: not 38
      (no earlier sell). So the label stream repeats SELL at 78 and 113.
    * Confirmed (step 10): ``CONF_BUY_W`` = 53 (w = 38 >= 30 + 3), 78 (a raw sell on that bar and v = 52 < 76), 128
      (w = 113 >= 103); not 101 (w = 78 < 80) nor 152 (w = 129 < 127 + 3: the label of 151 shows, the alarm stays
      silent). ``CONF_SELL_W`` = 64, 79, 114, 130.
    """
    c = closes_w()
    v = np.ones(c.size)
    for b, x in VOL_W.items():
        v[b] = x
    return from_close(c, 3.5, v)


def line_w():
    """The line of ``scenario_w``, from its docstring (not from the oracle)."""
    c = closes_w()
    a = np.full(c.size, nan)
    a[14:20] = 0.0
    a[20] = 971.5
    a[21:26] = c[21:26] - 10.5
    a[26:30] = 976.5
    a[30:38] = 977.5
    a[38:45] = c[38:45] + 10.5
    a[45:52] = 956.5
    a[52:56] = c[52:56] - 10.5
    a[56:63] = 966.5
    a[63:70] = c[63:70] + 10.5
    a[70:77] = 945.5
    a[77] = 946.5
    a[78] = 944.5
    a[79:92] = 944.5 - (np.arange(79, 92) - 78)
    a[92:100] = 931.5
    a[100] = 934.0
    a[101:106] = c[101:106] - 10.5
    a[106:113] = 949.0
    a[113:120] = c[113:120] + 10.5
    a[120:127] = 928.0
    a[127:129] = 929.0
    a[129] = 927.0
    a[130:143] = 927.0 - (np.arange(130, 143) - 129)
    a[143:151] = 914.0
    a[151:156] = c[151:156] - 10.5
    return a


def up_w():
    m = np.zeros(156, bool)
    for a, b in UP_W:
        m[a:b + 1] = True
    return m


# ───────────────────────────── 0. the contract ─────────────────────────────

def test_contract_signature_keys_dtypes():
    sig = inspect.signature(O.at)
    assert list(sig.parameters) == ["o", "h", "l", "c", "v", "coeff", "ap", "src", "showsignalsk", "novolumedata",
                                    "readings"]
    defaults = {k: p.default for k, p in sig.parameters.items() if p.default is not inspect.Parameter.empty}
    assert defaults == dict(v=None, coeff=1.0, ap=14, src="close", showsignalsk=True, novolumedata=False)
    assert defaults == dict(v=None, **O.DEFAULTS)
    assert all(sig.parameters[k].kind is inspect.Parameter.KEYWORD_ONLY
               for k in ("coeff", "ap", "src", "showsignalsk", "novolumedata"))
    assert sig.parameters["readings"].kind is inspect.Parameter.VAR_KEYWORD
    assert len(O.KEYS) == len(set(O.KEYS)) == 31
    assert set(O.KEYS) == set(FLOATS) | set(BOOLS) | set(INTS) | set(O.INT8_KEYS)
    assert len(O.READINGS) == 15 and all(len(v) >= 2 and len(set(v)) == len(v) for v in O.READINGS.values())
    o, h, l, c, v = walk(300, 1)
    r = O.at(o, h, l, c, v)
    assert tuple(r) == O.KEYS
    for k in O.KEYS:
        assert r[k].dtype == O.DTYPES[k] and r[k].shape == (300,), k
    for k in FLOATS:
        assert r[k].dtype == np.float64, k
    for k in BOOLS:
        assert r[k].dtype == np.bool_, k
    for k in INTS:
        assert r[k].dtype == np.int64 and r[k].min() >= -1, k
    assert r["color"].dtype == np.int8 and O.NA_INT == -1
    t = O.at_trace(o, h, l, c, v)
    assert tuple(t) == O.KEYS + O.EXTRA_KEYS and all(same(t[k], r[k]) for k in O.KEYS)
    for k in O.EXTRA_KEYS:
        assert t[k].dtype == np.float64 and t[k].shape == (300,), k
    # every reading's default is the script's: passing it changes nothing
    full = O.at(o, h, l, c, v, **{k: vals[0] for k, vals in O.READINGS.items()})
    assert not changed(full, r)


def test_inputs_refused_and_left_alone():
    o, h, l, c, v = walk(120, 3)
    keep = [x.copy() for x in (o, h, l, c, v)]
    O.at(o, h, l, c, v)
    O.at(o, h, l, c, novolumedata=True, src="ohlc4")
    assert all(bits(a, b) for a, b in zip(keep, (o, h, l, c, v)))
    with pytest.raises(ValueError):
        O.at(o, h, l, c)                                           # the MFI switch reads the volume
    for bad in (o, h, l, c, v):
        x = bad.copy()
        x[50] = nan
        args = [x if y is bad else y for y in (o, h, l, c, v)]
        with pytest.raises(ValueError):
            O.at(*args)
    for bad_v in (np.r_[v[:-1], -1.0], np.r_[v[:-1], np.inf]):
        with pytest.raises(ValueError):
            O.at(o, h, l, c, bad_v)
    with pytest.raises(ValueError):
        O.at(o, h, l, c, v[:-1])
    with pytest.raises(ValueError):
        O.at(o, h, l, c[:-1], v)
    with pytest.raises(ValueError):
        O.at(o.reshape(10, 12), h, l, c, v)
    with pytest.raises(ValueError):
        O.at(o, h, l, c, v[:-1], novolumedata=True)                # not read, but one value per bar (as port A)
    for kw in (dict(ap=0), dict(ap=2.5), dict(ap=True), dict(ap="14"), dict(ap=math.inf), dict(coeff=nan),
               dict(coeff=True), dict(coeff="1"), dict(coeff=math.inf), dict(showsignalsk=1), dict(novolumedata="no"),
               dict(src="vwap"), dict(src=5.0), dict(src=None), dict(src=c[:-1]), dict(atr_avg="ema"),
               dict(tr0=None), dict(switch_op="=>"), dict(bars_since="one"), dict(div0=True),
               dict(label_filter="alternate"), dict(confirmed="label_lag"), dict(rsi_guard="none")):
        with pytest.raises(ValueError):
            O.at(o, h, l, c, v, **kw)
    with pytest.raises(TypeError):
        O.at(o, h, l, c, v, atr_ma="sma")                          # unknown keyword
    with pytest.raises(TypeError):
        O.at(o, h, l, c, v, 1.0)                                   # the inputs are keyword-only
    base = O.at(o, h, l, c, v)
    assert not changed(O.at(o, h, l, c, v, ap=14.0), base)        # an integral float length
    assert not changed(O.at(o, h, l, c, v, coeff=1), base)        # an int multiplier
    assert not changed(O.at(o, h, l, c, v, showsignalsk=np.bool_(True)), base)
    # with the RSI switch the volume is not read, nor checked
    r1 = O.at(o, h, l, c, novolumedata=True)
    r2 = O.at(o, h, l, c, np.full(120, nan), novolumedata=True)
    assert not changed(r1, r2)


def test_short_series():
    o, h, l, c, v = walk(60, 4)
    full = O.at(o, h, l, c, v)
    full_r = O.at(o, h, l, c, novolumedata=True)
    for n in (0, 1, 2, 3, 13, 14, 15, 16, 17, 18, 30):
        r = O.at(o[:n], h[:n], l[:n], c[:n], v[:n])
        assert tuple(r) == O.KEYS and all(len(x) == n for x in r.values()), n
        assert all(same(r[k], full[k][:n]) for k in O.KEYS), n
        rr = O.at(o[:n], h[:n], l[:n], c[:n], novolumedata=True)
        assert all(same(rr[k], full_r[k][:n]) for k in O.KEYS), n


def test_sources_of_l9():
    """L9's source feeds the RSI branch only: by name, each built-in added left to right, or an array."""
    o, h, l, c, v = walk(400, 5)
    want = {"open": o, "high": h, "low": l, "close": c, "hl2": (h + l) / 2, "hlc3": (h + l + c) / 3,
            "ohlc4": (o + h + l + c) / 4, "hlcc4": (h + l + c + c) / 4}
    assert set(want) == set(O.SOURCES)
    for name, s in want.items():
        r = O.at(o, h, l, c, novolumedata=True, src=name)
        assert same(r["rsi"], I.rsi(s, 14)), name
        assert not changed(r, O.at(o, h, l, c, novolumedata=True, src=s.copy())), name
        # without the switch the source is never read
        assert not changed(O.at(o, h, l, c, v, src=name), O.at(o, h, l, c, v)), name
    assert changed(O.at(o, h, l, c, novolumedata=True, src="open"), O.at(o, h, l, c, novolumedata=True))


def test_oracle_imports_only_stdlib_and_numpy():
    """Independence: the oracle imports nothing from the repository (no port A, no house helper)."""
    tree = ast.parse(Path(O.__file__).read_text(encoding="utf-8"))
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            mods.add((node.module or "").split(".")[0])
    assert mods <= {"__future__", "math", "typing", "numpy"}, mods


# ───────────────────────────── 1. the built-ins against the house helpers ─────────────────────────────

@pytest.mark.parametrize("seed, p0, vol", [(6, 1500.0, 2.0), (7, 30000.0, 100.0), (8, 50.0, 0.3)])
def test_builtins_equal_house_helpers(seed, p0, vol):
    o, h, l, c, v = walk(1500, seed, p0, vol)
    r = O.at(o, h, l, c, v)
    tr = I.true_range(h, l, c)
    tr[0] = nan
    assert bits(r["tr"], tr)
    assert bits(r["atr"], I.sma(tr, 14))
    t = O.at_trace(o, h, l, c, v)
    assert bits(r["upper"], I.math_sum(t["flow_up"], 14)) and bits(r["lower"], I.math_sum(t["flow_dn"], 14))
    assert bits(t["dtp"], I.change(r["tp"]))
    assert bits(r["at2"], I.hist(r["at"], 2))
    assert same(r["raw_buy"], I.crossover(r["at"], r["at2"])) and same(r["raw_sell"], I.crossunder(r["at"], r["at2"]))
    assert same(r["price_cross"], I.cross(c, r["at"]))
    assert same(r["candle_over"], I.crossover(l, r["at"])) and same(r["candle_under"], I.crossunder(h, r["at"]))
    a1 = I.hist(r["at"], 1)
    assert same(r["price_cross_after"], I.cross(I.hist(c, 1), a1))
    assert same(r["candle_over_after"], I.crossover(I.hist(l, 1), a1))
    assert same(r["candle_under_after"], I.crossunder(I.hist(h, 1), a1))
    rr = O.at_trace(o, h, l, c, novolumedata=True)
    assert bits(rr["rsi"], I.rsi(c, 14))
    ch = I.change(c)
    with np.errstate(invalid="ignore"):
        assert bits(rr["avg_gain"], I.rma(np.maximum(ch, 0.0), 14))
        assert bits(rr["avg_loss"], I.rma(np.maximum(-ch, 0.0), 14))
    assert np.all(np.isnan(rr["mfi"])) and np.all(np.isnan(r["rsi"]))


def test_mfi_exact_rational():
    """The MFI against exact rational arithmetic on the same doubles: equal to rounding (a few ulps of 100)."""
    o, h, l, c, v = walk(300, 9)
    r = O.at(o, h, l, c, v)
    tp = [Fraction(float(x)) for x in r["tp"]]
    vv = [Fraction(float(x)) for x in v]
    for t in range(13, 300):
        up = dn = Fraction(0)
        for i in range(t - 13, t + 1):
            d = None if i == 0 else tp[i] - tp[i - 1]
            if d is None or d > 0:
                up += vv[i] * tp[i]
            if d is None or d < 0:
                dn += vv[i] * tp[i]
        exact = 100 - 100 / (1 + up / dn)
        assert abs(r["mfi"][t] - float(exact)) <= 1e-11, t
        assert abs(r["upper"][t] - float(up)) <= 1e-15 * float(up) * 14 + 1e-300, t


def test_call_sites_on_their_own():
    # Sma: the reference order, na until 3 values, an na in the window makes it na
    s = O.Sma(3)
    got = [s(x) for x in (nan, 3.0, 6.0, 9.0, 12.0)]
    assert math.isnan(got[0]) and math.isnan(got[1]) and math.isnan(got[2])
    assert got[3] == 9.0 / 3 + 6.0 / 3 + 3.0 / 3 and got[4] == 12.0 / 3 + 9.0 / 3 + 6.0 / 3
    # Sum: from 0.0, this bar first
    s = O.Sum(2)
    assert [s(x) for x in (1.0, 2.0, 4.0)][1:] == [3.0, 6.0]
    # Rma: na until 3 values (the SMA seed in the na branch), then 1/3 x + 2/3 prev
    r = O.Rma(3)
    got = [r(x) for x in (nan, 3.0, 6.0, 9.0, 0.0)]
    assert math.isnan(got[2]) and got[3] == 9.0 / 3 + 6.0 / 3 + 3.0 / 3
    assert got[4] == (1 / 3) * 0.0 + (1 - 1 / 3) * got[3]
    # Change
    ch = O.Change()
    got = [ch(x) for x in (5.0, 7.0, 6.5)]
    assert math.isnan(got[0]) and got[1:] == [2.0, -0.5]
    # Rsi: flat closes give both averages 0: the house 100, the reference na
    flat = [100.0] * 20
    house, ref = O.Rsi(14), O.Rsi(14, guard="reference")
    gh, gr = [house(x) for x in flat], [ref(x) for x in flat]
    assert all(math.isnan(x) for x in gh[:14]) and all(x == 100.0 for x in gh[14:])
    assert all(math.isnan(x) for x in gr)
    # Mfi: bar 0 in both sums; equal flows 50; no falling tp gives 100; nothing moving gives na
    m = O.Mfi(2)
    assert math.isnan(m(10.0, 1.0)) and math.isnan(m.upper) and math.isnan(m.lower)      # one value of two
    m(10.0, 3.0)                                           # bar 0 counts 10 in both; a zero change adds nothing
    assert (m.upper, m.lower) == (10.0, 10.0)
    assert m(11.0, 1.0) == 100.0                           # window {flat, rise}: lower = 0 < upper
    assert m(11.0, 5.0) == 100.0 and (m.upper, m.lower) == (11.0, 0.0)
    assert math.isnan(m(11.0, 5.0))                        # two flat bars: 0 / 0
    m = O.Mfi(3)
    for x, vol in ((10.0, 1.0), (11.0, 10.0), (10.0, 11.0)):
        out = m(x, vol)
    assert (m.upper, m.lower) == (10.0 + 110.0, 10.0 + 110.0) and out == 50.0
    # BarsSince: 0 on the event, na before, an na condition is no event
    for mode, before, on in (("pine", None, 0), ("from_one", None, 1), ("zero_before", 0, 0)):
        b = O.BarsSince(mode)
        got = [b(x, t) for t, x in enumerate((None, False, True, False, False, True, None))]
        assert got[:2] == [before, before] and got[2] == on and got[4] == on + 2 and got[5] == on and got[6] == on + 1
    # the crosses: ties and na
    assert O.crossover(2.0, 1.0, 1.0, 1.0) and not O.crossover(2.0, 1.0, 1.0, 1.0, strict=True)
    assert O.crossunder(0.0, 1.0, 1.0, 1.0) and not O.crossunder(0.0, 1.0, 1.0, 1.0, strict=True)
    assert not O.crossover(2.0, 1.0, nan, 1.0) and not O.crossunder(0.0, 1.0, 1.0, nan)
    assert O.cross(2.0, 1.0, 1.0, 1.0) and O.cross(1.0, 1.0, 2.0, 1.0)              # the side of ">" changes
    # strict: a tie on the previous bar is no side; a tie on this bar is still "not above" (the reconciliation)
    assert not O.cross(2.0, 1.0, 1.0, 1.0, strict=True) and O.cross(1.0, 1.0, 2.0, 1.0, strict=True)
    assert O.cross(0.0, 1.0, 2.0, 1.0, strict=True) and not O.cross(1.0, 2.0, nan, 1.0)
    # math.max / math.min of two zeros, whatever the order (IEEE 754-2019): +0.0 / -0.0
    assert [math.copysign(1.0, O.pmax(x, y)) for x, y in ((-0.0, 0.0), (0.0, -0.0), (-0.0, -0.0))] == [1.0, 1.0, -1.0]
    assert [math.copysign(1.0, O.pmin(x, y)) for x, y in ((-0.0, 0.0), (0.0, -0.0), (0.0, 0.0))] == [-1.0, -1.0, 1.0]


# ───────────────────────────── 2. the spec's hand tests (section 10) ─────────────────────────────

def test_scenario_w_every_value():
    """Every key of ``scenario_w`` against its docstring's arithmetic (the crosses from the hand line)."""
    o, h, l, c, v = scenario_w()
    r = O.at(o, h, l, c, v)
    line = line_w()
    assert bits(r["at"], line)
    assert same(r["up_mode"][14:], up_w()[14:])
    assert bars_of(r["raw_buy"]) == RAW_BUY_W and bars_of(r["raw_sell"]) == RAW_SELL_W
    assert bars_of(r["BUY"]) == BUY_W and bars_of(r["SELL"]) == SELL_W
    assert bars_of(r["potential_buy"]) == BUY_W and bars_of(r["potential_sell"]) == SELL_W
    assert bars_of(r["confirmed_buy"]) == CONF_BUY_W and bars_of(r["confirmed_sell"]) == CONF_SELL_W
    assert O.events(r) == [(52, 1), (63, -1), (77, 1), (78, -1), (113, -1), (127, 1), (129, -1), (151, 1)]
    # the counters, from the raw signal lists
    rb, rs = np.zeros(156, bool), np.zeros(156, bool)
    rb[RAW_BUY_W], rs[RAW_SELL_W] = True, True
    for k, want in (("K1", barssince_np(rb)), ("K2", barssince_np(rs)), ("O1", lag(barssince_np(rb), -1)),
                    ("O2", lag(barssince_np(rs), -1))):
        assert same(r[k], want), k
    assert (r["K1"][100], r["K2"][100], r["O1"][100]) == (0, 22, 22)       # 22 > 22 is false: no BUY at 100
    assert (r["K1"][151], r["K2"][151], r["O1"][151]) == (0, 22, 23)       # 23 > 22: BUY at 151
    assert (r["O1"][151], r["K2"][152]) == (23, 23)                        # 23 > 23 is false: no Confirmed at 152
    # the levels
    t = np.arange(156)
    assert math.isnan(r["tr"][0]) and np.all(r["tr"][np.isin(t, GAPS_W)] == 28.0)
    assert np.all(r["tr"][(t > 0) & ~np.isin(t, GAPS_W)] == 7.0)
    hi = ((t >= 78) & (t <= 91)) | ((t >= 129) & (t <= 142))
    assert np.all(np.isnan(r["atr"][:14])) and np.all(r["atr"][14:][hi[14:]] == 8.5)
    assert np.all(r["atr"][14:][~hi[14:]] == 7.0)
    assert bits(r["upT"][14:], l[14:] - r["atr"][14:]) and bits(r["downT"][14:], h[14:] + r["atr"][14:])
    assert bits(r["tp"], c)
    # the display keys and the crosses, from the hand line
    a2, a1, a3 = I.hist(line, 2), I.hist(line, 1), I.hist(line, 3)
    with np.errstate(invalid="ignore"):
        col = np.where(line > a2, 1, np.where(line < a2, -1, np.where(a1 > a3, 1, -1))).astype(np.int8)
    assert bits(r["at2"], a2) and same(r["color"], col)
    assert bars_of(r["price_cross"]) == bars_of(I.cross(c, line)) == [34, 49, 59, 74, 78, 96, 109, 124, 129, 147]
    assert bars_of(r["candle_over"]) == bars_of(I.crossover(l, line)) == [50, 75, 97, 125, 148]
    assert bars_of(r["candle_under"]) == bars_of(I.crossunder(h, line)) == [35, 60, 78, 110, 129]
    for k in ("price_cross", "candle_over", "candle_under"):
        assert bars_of(r[k + "_after"]) == [b + 1 for b in bars_of(r[k])], k
    # the label levels (display): at[t-2] x 0.9999 / x 1.0001 on the label bars only
    tr_ = O.at_trace(o, h, l, c, v)
    assert bars_of(~np.isnan(tr_["label_buy"])) == BUY_W and bars_of(~np.isnan(tr_["label_sell"])) == SELL_W
    assert tr_["label_buy"][52] == line[50] * 0.9999 and tr_["label_sell"][63] == line[61] * 1.0001
    check_invariants(r)


def test_hand_1_tr_na_on_bar_0_and_atr_from_bar_14():
    """``ta.tr`` is na on bar 0, so the SMA of 14 true ranges first exists on bar 14 (bars 1-14)."""
    o, h, l, c, v = scenario_w()
    r = O.at(o, h, l, c, v)
    assert math.isnan(r["tr"][0]) and r["tr"][1] == 7.0
    assert first_value(r["atr"]) == 14 and r["atr"][14] == 7.0
    for k in ("upT", "downT", "at"):
        assert first_value(r[k]) == 14, k
    assert (r["upT"][14], r["downT"][14]) == (986.0 - 10.5, 986.0 + 10.5)
    # high - low on bar 0 (ta.tr(true)) would start it on bar 13: 14 x 7 / 14
    alt = O.at(o, h, l, c, v, tr0="hl")
    assert alt["tr"][0] == 7.0 and first_value(alt["atr"]) == 13 and alt["atr"][13] == 7.0
    assert same(alt["atr"][14:], r["atr"][14:])                             # bar 0 has left every later window


def test_hand_2_zero_line():
    """A falling start (MFI 0 on bars 14-19) gives at = 0 exactly from bar 14 to the first up-mode bar (20), where the
    line jumps to upT = 982 - 10.5: a raw buy (bar >= 17), not labelled (no earlier raw buy)."""
    o, h, l, c, v = scenario_w()
    r = O.at(o, h, l, c, v)
    assert np.all(r["mfi"][14:20] == 0.0) and not r["up_mode"][14:20].any()
    assert np.all(r["at"][14:20] == 0.0) and r["at"][20] == 971.5
    assert r["mfi"][20] == pytest.approx(100 - 100 / (1 + 982000 / 12831), abs=1e-12)    # 98.71: up
    assert r["raw_buy"][20] and not r["BUY"][20] and r["K1"][20] == 0 and r["O1"][20] == -1
    assert not r["raw_buy"][:20].any() and not r["raw_sell"][:20].any()
    # the jump is a raw buy only from bar 17: at[t-3] must exist. Falling closes to bar J - 1, then a rise with a
    # volume of 1000 at bar J (up mode from J on): J = 14 has no zero line, J = 15 and 16 jump without a raw buy
    for J in range(14, 21):
        cc = np.r_[1000.0 - np.arange(J), 1000.0 - J + 1 + np.arange(1, 13)]
        vv = np.ones(cc.size)
        vv[J] = 1000.0
        rj = O.at(*from_close(cc, 3.5, vv))
        assert np.all(rj["at"][14:J] == 0.0) and rj["at"][J] == cc[J] - 10.5, J
        assert bars_of(rj["raw_buy"]) == ([J] if J >= 17 else []), J
        assert not rj["BUY"].any(), J


def test_hand_3_ratchet():
    """Up mode never lowers the line: bars 26-29 keep 976.5 while upT is 975.5, 974.5, 975.5, 976.5. After the change to
    down mode on bar 31 the line keeps 977.5 while high + ATR >= 977.5 (downT 995.5 .. 977.5 on bars 31-37) and falls
    on bar 38 (downT 974.5). The same after every change of mode."""
    o, h, l, c, v = scenario_w()
    r = O.at(o, h, l, c, v)
    assert r["up_mode"][26:30].all() and list(r["upT"][26:30]) == [975.5, 974.5, 975.5, 976.5]
    assert np.all(r["at"][25:30] == 976.5) and r["at"][30] == 977.5
    assert not r["up_mode"][31:45].any()
    assert list(r["downT"][31:38]) == [995.5, 992.5, 989.5, 986.5, 983.5, 980.5, 977.5]
    assert np.all(r["at"][30:38] == 977.5) and r["at"][38] == 974.5
    # down mode never raises it; on bars 45-51 (up mode) the line keeps 956.5 although the closes rise by 3 a bar
    assert np.all(r["at"][44:52] == 956.5) and r["at"][52] == 957.5
    assert np.all(np.diff(r["at"][31:45]) <= 0) and np.all(np.diff(r["at"][20:31]) >= 0)


def test_hand_4_flat_line_second_raw_buy():
    """The line is flat on bars 25-29 (976.5) and rises on bar 30: at[29] = 976.5 <= at[27] = 976.5, so a second raw
    buy follows the first (bar 20) with no raw sell in between; it is not labelled (no raw sell yet: K2 is na)."""
    o, h, l, c, v = scenario_w()
    r = O.at(o, h, l, c, v)
    assert bars_of(r["raw_buy"][:38]) == [20, 30] and not r["raw_sell"][:38].any()
    assert r["at"][29] == r["at"][27] == 976.5 and r["at"][30] == 977.5 > r["at"][28]
    assert not r["BUY"][30] and r["O1"][30] == 9 and r["K2"][30] == -1
    # the strict reading of the previous bar's tie loses both buys
    assert not O.at(o, h, l, c, v, cross_prev="strict")["raw_buy"][:38].any()


def test_hand_5_w_is_v_plus_1():
    """Raw buy at 77 and raw sell at 78 (w = v + 1), raw buy at 100: no BUY at 100 (O1 = 99 - 77 = 22, K2 = 100 - 78 =
    22), and the next raw sell (113) is labelled SELL again: the labels read B 77, S 78, S 113. The spec's own example
    on a hand-made line: raw B 100, S 101, B 110, S 120 give the labels B 100, S 101, S 120."""
    o, h, l, c, v = scenario_w()
    r = O.at(o, h, l, c, v)
    assert r["raw_buy"][77] and r["raw_sell"][78] and r["raw_buy"][100] and r["raw_sell"][113]
    assert r["BUY"][77] and r["SELL"][78] and not r["BUY"][100] and r["SELL"][113]
    assert [e for e in O.events(r) if 70 <= e[0] <= 120] == [(77, 1), (78, -1), (113, -1)]
    # the stage on the spec's line: a step up (buy) or down (sell) from a flat stretch
    line = steps_line({14: 10.0, 30: 11.0, 50: 9.0, 100: 10.0, 101: 8.0, 110: 9.0, 120: 7.0}, 130)
    s = drive(line)
    assert bars_of(s["raw_buy"]) == [30, 100, 110] and bars_of(s["raw_sell"]) == [50, 101, 120]
    assert bars_of(s["BUY"]) == [100] and bars_of(s["SELL"]) == [101, 120]
    assert bars_of(s["confirmed_buy"]) == [101] and bars_of(s["confirmed_sell"]) == [102, 121]
    assert (s["O1"][110], s["K2"][110]) == (9, 9)                           # 109 - 100 against 110 - 101
    alt = drive(line, label_filter="last_other")                            # w >= v + 1 labels 110 as well
    assert bars_of(alt["BUY"]) == [100, 110]


def test_hand_6_confirmed_silent_on_w_is_v_plus_2():
    """Raw buy at 127, raw sell at 129 (w = v + 2), raw buy at 151: the BUY label shows at 151 (w = 129 >= 127 + 2)
    and the Confirmed alarm stays silent at 152 (O1[151] = 150 - 127 = 23, K2[152] = 152 - 129 = 23). The label
    shifted by one bar (the misreading) would fire. On a hand-made line: w = v + 2 is silent, w = v + 3 fires, and a
    raw sell on bar t fires the alarm of an unlabelled raw buy on t - 1."""
    o, h, l, c, v = scenario_w()
    r = O.at(o, h, l, c, v)
    assert r["raw_buy"][127] and r["raw_sell"][129] and r["BUY"][151] and not r["confirmed_buy"][152]
    assert O.at(o, h, l, c, v, confirmed="label_shift")["confirmed_buy"][152]
    for w, fires in ((32, False), (33, True)):
        levels = {14: 10.0, 30: 11.0, w: 9.0, 60: 10.0}
        s = drive(steps_line(levels, 70))
        assert bars_of(s["raw_buy"]) == [30, 60] and bars_of(s["raw_sell"]) == [w], w
        assert bars_of(s["BUY"]) == [60] and bool(s["confirmed_buy"][61]) is fires, w
        assert drive(steps_line(levels, 70), confirmed="label_shift")["confirmed_buy"][61], w
    # B 100, S 101, B 110 (unlabelled), then a raw sell at 111: the Confirmed BUY of 111 fires (v = 100 < 109)
    line = steps_line({14: 10.0, 30: 11.0, 50: 9.0, 100: 10.0, 101: 8.0, 110: 9.0, 111: 7.0}, 130)
    s = drive(line)
    assert s["raw_buy"][110] and s["raw_sell"][111] and not s["BUY"][110] and s["confirmed_buy"][111]
    assert not drive(line, confirmed="label_shift")["confirmed_buy"][111]


def test_hand_7_mfi_lower_zero_and_zero_volume():
    """(a) Closes 1000 + t, volume 1: from bar 14 no window holds a falling tp, so lower = 0 and the MFI is exactly 100
    (IEEE: upper / 0 = inf); on bar 13 bar 0's tp (1000) is in both sums: 100 - 100 / (1 + 14091 / 1000). The line
    starts at upT[14] = 1014 - 10.5. (b) Zero volume on every bar: both sums are 0, the MFI is na (0 / 0) on every
    bar, every bar is down mode, and the line is 0 from bar 14 on, with no signal at all."""
    o, h, l, c, v = from_close(1000.0 + np.arange(40.0))
    r = O.at(o, h, l, c, v)
    assert r["mfi"][13] == 100 - 100 / (1 + 14091.0 / 1000.0) and (r["upper"][13], r["lower"][13]) == (14091.0, 1000.0)
    assert np.all(r["lower"][14:] == 0.0) and np.all(r["mfi"][14:] == 100.0) and r["up_mode"][14:].all()
    assert r["at"][14] == 1003.5 and bits(r["at"][14:], c[14:] - 10.5)
    z = O.at(o, h, l, c, np.zeros(40))
    assert np.all(np.isnan(z["mfi"])) and np.all(z["upper"][13:] == 0.0) and np.all(z["lower"][13:] == 0.0)
    assert not z["up_mode"].any() and np.all(z["at"][14:] == 0.0)
    for k in BOOLS:
        if k != "up_mode":
            assert not z[k].any(), k


def test_hand_8_mfi_exactly_50_is_up_mode():
    """Closes 1000 with one rise to 1001 at bar 10 (volume 1000) and the fall back at bar 11 (volume 1001): both flows
    are 1,001,000, every other bar is flat (no flow), so upper == lower and the MFI is exactly 100 - 100 / 2 = 50 on
    bars 14-23: up mode (>=), the line at upT = 1000 - 10.5 from bar 14. Strict (>) gives down mode and the zero
    line."""
    cc = np.full(30, 1000.0)
    cc[10] = 1001.0
    vv = np.ones(30)
    vv[10], vv[11] = 1000.0, 1001.0
    o, h, l, c, v = from_close(cc, 3.5, vv)
    r = O.at(o, h, l, c, v)
    assert np.all(r["upper"][14:24] == 1001000.0) and np.all(r["lower"][14:24] == 1001000.0)
    assert np.all(r["mfi"][14:24] == 50.0) and r["up_mode"][14:24].all()
    assert r["mfi"][24] == 0.0 and np.all(np.isnan(r["mfi"][25:]))                # only the fall, then nothing
    assert np.all(r["at"][14:] == 989.5)                                           # held in down mode afterwards
    s = O.at(o, h, l, c, v, switch_op=">")
    assert not s["up_mode"][14:24].any() and np.all(s["at"][14:] == 0.0)


# ───────────────────────────── 3. the traps (spec section 9) ─────────────────────────────

def test_trap_01_the_atr_is_a_simple_average():
    """L8 is an SMA of the true range: one true range of 28 among 7s lifts it by 21 / 14 = 1.5 for exactly 14 bars.
    Wilder's RMA would jump by 1.5 and then decay by 13/14 a bar, never back to 7 exactly."""
    cc = np.r_[1000.0 + np.arange(30), 1029.0 - 24.5, 1004.5 + np.arange(1, 30)]
    r = O.at(*from_close(cc))
    assert r["tr"][30] == 28.0 and np.all(r["atr"][30:44] == 8.5) and np.all(r["atr"][44:] == 7.0)
    w = O.at(*from_close(cc), atr_avg="rma")
    assert w["atr"][30] == pytest.approx(7.0 + 1.5, abs=1e-12) and np.all(w["atr"][44:] > 7.0)
    assert w["atr"][31] == pytest.approx(7.0 + 1.5 * 13 / 14, abs=1e-12)
    o, h, l, c, v = walk(800, 10)
    base, alt = O.at(o, h, l, c, v), O.at(o, h, l, c, v, atr_avg="rma")
    assert np.mean(base["at"][100:] != alt["at"][100:]) > 0.5                         # another line on most bars
    ta_atr = O.at(o, h, l, c, v, atr_avg="rma", tr0="hl")["atr"]
    assert bits(ta_atr, I.atr(h, l, c, 14))                                            # ta.atr(14) itself


def test_trap_02_the_true_range_is_na_on_bar_0():
    """``ta.tr`` = ``ta.tr(false)``. With high - low on bar 0 the ATR starts on bar 13: here bar 13 is up mode (MFI
    86.7: bar 0 counts in both sums, bars 1-12 rise) and bar 14 down mode (a fall with volume 100), so the
    misreading starts the line at upT[13] = 1011 - 10.5 = 1000.5 and holds it, where the script has the zero line.
    They merge on bar 21 (upT = 1011 - 10.5 = 1000.5 in up mode, from the zero line and from the held level alike),
    and the first raw buy moves from bar 20 to bar 22."""
    cc = np.r_[1000.0 + np.arange(13), 1011.0, 1010.0, 1009.0 - np.arange(5), 1008.0 + 3 * np.arange(11)]
    vv = np.ones(cc.size)
    vv[14], vv[20] = 100.0, 1e6
    o, h, l, c, v = from_close(cc, 3.5, vv)
    r = O.at(o, h, l, c, v)
    alt = O.at(o, h, l, c, v, tr0="hl")
    assert r["mfi"][13] == pytest.approx(100 - 100 / (1 + 13078 / 2011), abs=1e-12) and r["up_mode"][13]
    assert r["mfi"][14] == pytest.approx(100 - 100 / (1 + 12078 / 102011), abs=1e-12) and not r["up_mode"][14]
    assert math.isnan(r["at"][13]) and np.all(r["at"][14:20] == 0.0) and r["at"][20] == 1008.0 - 10.5
    assert alt["atr"][13] == 7.0 and np.all(alt["at"][13:21] == 1000.5)
    assert O.merge_bar(r["at"], alt["at"]) == 21 and r["at"][21] == 1000.5
    assert bars_of(r["raw_buy"])[:1] == [20] and bars_of(alt["raw_buy"])[:1] == [22]


def test_trap_03_the_sma_order():
    """The reference order (x[i] / 14 added from this bar back) against a running sum: the ATR differs in the last
    bits on many bars (at most a few 1e-16 relative), the line only where it takes a new level, no signal moves."""
    o, h, l, c, v = walk(4000, 11)
    base, alt = O.at(o, h, l, c, v), O.at(o, h, l, c, v, sma_order="running")
    ok = ~np.isnan(base["atr"])
    assert np.sum(base["atr"][ok] != alt["atr"][ok]) > 100
    assert np.nanmax(np.abs(base["atr"] - alt["atr"]) / base["atr"]) < 1e-15
    assert set(changed(base, alt)) <= {"atr", "upT", "downT", "at", "at2"}
    assert not bits(base["at"], alt["at"])


def test_trap_04_the_switch_is_at_or_above_50():
    """MFI exactly 50 is up mode (hand test 8); with the RSI switch, closes alternating +1 / -1 give average gains and
    losses of exactly 0.5 (7 of each among bars 1-14) and an RSI of exactly 50 on bar 14: up mode as well."""
    cc = 1000.0 + (np.arange(30) % 2)
    r = O.at(*from_close(cc), novolumedata=True)
    assert r["rsi"][14] == 50.0 and r["up_mode"][14] and r["at"][14] == cc[14] - 10.5
    s = O.at(*from_close(cc), novolumedata=True, switch_op=">")
    assert not s["up_mode"][14] and s["at"][14] == 0.0


def test_trap_05_the_mfi_is_signed_by_hlc3():
    """A bar whose close rises (1000 -> 1001) while its hlc3 falls (low 990.5: (1001.5 + 990.5 + 1001) / 3 = 997.67 <
    1000), with a volume of 1e6: by hlc3 it is a falling flow (down mode), by the close a rising one (up mode)."""
    cc = np.full(30, 1000.0)
    o, h, l, c, v = from_close(cc)
    h[20], l[20], c[20] = 1001.5, 990.5, 1001.0
    c[21:] = 1001.0
    h[21:], l[21:] = 1004.5, 997.5
    o[21] = 1001.0
    v[20] = 1e6
    r = O.at(o, h, l, c, v)
    assert r["tp"][20] < r["tp"][19] and c[20] > c[19]
    assert r["lower"][20] == pytest.approx(1e6 * r["tp"][20], rel=1e-15) and not r["up_mode"][20]
    a = O.at(o, h, l, c, v, mfi_change="close")
    assert a["up_mode"][20] and a["upper"][20] >= 1e6 * a["tp"][20]


def test_trap_06_the_mfi_on_bar_0():
    """Bar 0's change is na: its volume x tp enters both sums, and only the window of bar 13 holds it. "neither"
    changes upper, lower and mfi on bar 13 only (closes 1000 + t: 13091 + 1000 = 14091 against 13091, 1000 against
    0)."""
    o, h, l, c, v = from_close(1000.0 + np.arange(40.0))
    r, a = O.at(o, h, l, c, v), O.at(o, h, l, c, v, mfi_bar0="neither")
    assert (r["upper"][13], r["lower"][13]) == (14091.0, 1000.0) and (a["upper"][13], a["lower"][13]) == (13091.0, 0.0)
    assert a["mfi"][13] == 100.0 and r["mfi"][13] < 100.0
    assert changed(r, a) == ["upper", "lower", "mfi"]
    for k in ("upper", "lower", "mfi"):
        assert same(r[k][14:], a[k][14:]) and same(r[k][:13], a[k][:13]), k
    o, h, l, c, v = walk(600, 12)
    r, a = O.at(o, h, l, c, v), O.at(o, h, l, c, v, mfi_bar0="neither")
    assert changed(r, a) == ["upper", "lower", "mfi"] or changed(r, a) == ["upper", "mfi"] or \
        changed(r, a) == ["lower", "mfi"]
    assert all(same(r[k][14:], a[k][14:]) for k in O.KEYS)


def test_trap_07_the_hlc3_order():
    """hlc3 added left to right; another order changes last bits only (0.1 + 0.2 + 0.3 is 0.6000000000000001 left to
    right and 0.6 from the right)."""
    o, h, l, c, v = from_close(np.full(20, 0.3), 0.0)
    h[:], l[:] = 0.1, 0.2
    assert O.at(o, h, l, c, v)["tp"][0] == 0.6000000000000001 / 3
    assert O.at(o, h, l, c, v, hlc3_order="right")["tp"][0] == 0.6 / 3
    o, h, l, c, v = walk(3000, 13)
    base, alt = O.at(o, h, l, c, v), O.at(o, h, l, c, v, hlc3_order="right")
    assert np.sum(base["tp"] != alt["tp"]) > 100 and np.max(np.abs(base["tp"] - alt["tp"]) / base["tp"]) < 1e-15
    assert set(changed(base, alt)) <= {"tp", "upper", "lower", "mfi"}


def test_trap_08_the_mfi_sum_order():
    """``math.sum`` from this bar back against a running sum: last bits of upper and lower, and more where a sum
    should be exactly 0: a running sum leaves a residue, so the lower = 0 and 0 / 0 cases of trap 9 disappear."""
    o, h, l, c, v = walk(3000, 14)
    base, alt = O.at(o, h, l, c, v), O.at(o, h, l, c, v, sum_order="running")
    assert np.sum(base["upper"][13:] != alt["upper"][13:]) > 100
    assert set(changed(base, alt)) <= {"upper", "lower", "mfi", "up_mode", "at", "at2", "color", "raw_buy",
                                       "raw_sell", "K1", "K2", "O1", "O2", "BUY", "SELL", "potential_buy",
                                       "potential_sell", "confirmed_buy", "confirmed_sell", "price_cross",
                                       "candle_over", "candle_under", "price_cross_after", "candle_over_after",
                                       "candle_under_after"}
    # closes falling by 0.1 on bars 1-15, rising from bar 16, volumes 1.0, 1.1, ..: from bar 30 no window holds a
    # falling tp, so the sum from this bar back is exactly 0; the running sum keeps a (negative) residue instead
    o, h, l, c, v = from_close(np.r_[1000.0 - 0.1 * np.arange(16), 998.5 + 0.1 * np.arange(1, 45)], 3.5,
                               1.0 + 0.1 * np.arange(60))
    exact, run = O.at(o, h, l, c, v), O.at(o, h, l, c, v, sum_order="running")
    assert np.all(exact["lower"][30:] == 0.0) and np.all(exact["mfi"][30:] == 100.0)
    assert np.all(run["lower"][30:] != 0.0) and np.all(np.abs(run["lower"][30:]) < 1e-9)


def test_trap_09_mfi_division_by_zero():
    """IEEE: a window without a falling tp has lower = 0 and the MFI is 100 (up mode); 0 / 0 is na (down mode). Pine
    turning x / 0 into na ("na") makes the first case down mode too: the line of hand test 7a starts at 0."""
    o, h, l, c, v = from_close(1000.0 + np.arange(40.0))
    r, a = O.at(o, h, l, c, v), O.at(o, h, l, c, v, div0="na")
    assert np.all(r["mfi"][14:] == 100.0) and np.all(np.isnan(a["mfi"][14:]))
    assert r["at"][14] == 1003.5 and np.all(a["at"][14:] == 0.0)
    assert O.pdiv(1.0, 0.0) == math.inf and O.pdiv(-1.0, 0.0) == -math.inf and math.isnan(O.pdiv(0.0, 0.0))
    assert O.pdiv(1.0, -0.0) == -math.inf and math.isnan(O.pdiv(1.0, 0.0, "na"))


def test_trap_10_nz_gives_the_zero_line():
    """``nz`` makes the previous line 0 before the first value. Starting from the first level instead ("first"):
    ``scenario_w``'s line starts at downT[14] = 986 + 10.5 = 996.5 and follows downT down to 991.5 (bar 19), is held
    there through the up stretch (upT <= 977.5), and falls on bar 33 (downT = 979 + 10.5 = 989.5): its first raw
    signal is a sell at 33 instead of the buy at 20, and the BUY of 52 is gone (no raw buy before it). It merges on bar
    37 (downT 977.5 <= both lines)."""
    o, h, l, c, v = scenario_w()
    r, a = O.at(o, h, l, c, v), O.at(o, h, l, c, v, at_seed="first")
    assert np.all(r["at"][14:20] == 0.0)
    assert list(a["at"][14:20]) == [996.5, 995.5, 994.5, 993.5, 992.5, 991.5]
    assert np.all(a["at"][19:33] == 991.5) and a["at"][33] == 989.5
    assert O.raw_events(a)[0] == (33, -1) and O.raw_events(r)[0] == (20, 1)
    assert O.merge_bar(r["at"], a["at"]) == 37
    assert not a["BUY"][52] and r["BUY"][52]


def test_trap_11_the_ternary_nests_to_the_right():
    """The ternaries nest to the right (the switch picks the up choice, p if upT < p else upT, or the down choice, p if
    downT > p else downT): in up mode the line is max(upT, p), in down mode min(downT, p), on every bar where it exists
    (random walks, also with other multipliers)."""
    for seed, coeff in ((15, 1.0), (16, 0.5), (17, 3.0)):
        o, h, l, c, v = walk(1500, seed)
        t = O.at_trace(o, h, l, c, v, coeff=coeff)
        ok = ~np.isnan(t["at"])
        with np.errstate(invalid="ignore"):
            want = np.where(t["up_mode"], np.maximum(t["upT"], t["p"]), np.minimum(t["downT"], t["p"]))
        assert bits(t["at"][ok], want[ok]), seed
        assert np.array_equal(t["p"], np.r_[0.0, np.nan_to_num(t["at"][:-1], nan=0.0)])


def test_trap_12_crosses_and_ties():
    """crossover needs <= on the previous bar, crossunder >=, ``ta.cross`` the sides of ">". ``scenario_w``'s raw
    signals all follow a flat stretch (at[t-1] == at[t-3]) except the sells of 78 and 129, the only ones left with the
    strict reading. A close equal to the line: ``ta.cross`` fires when the close leaves it upwards (the side of ">"
    changes), the strict reading does not (a tie on the previous bar is no side); a close falling from above onto the
    line crosses under both (this bar's tie is "not above"; the strict ``ta.cross`` was changed to that at the
    reconciliation)."""
    o, h, l, c, v = scenario_w()
    s = O.at(o, h, l, c, v, cross_prev="strict")
    assert O.raw_events(s) == [(78, -1), (129, -1)]
    assert not s["BUY"].any() and not s["SELL"].any()
    line = np.r_[np.full(14, nan), np.full(10, 100.0)]
    close = np.r_[np.full(14, 99.0), [99.0, 100.0, 101.0, 100.0, 99.0, 99.0, 101.0, 101.0, 100.0, 100.0]]
    d = drive(line, close)
    # 100 -> 101 (up from a tie), 101 -> 100 (the side of ">" changes onto the tie), 99 -> 101, 101 -> 100 again
    assert bars_of(d["price_cross"]) == [16, 17, 20, 22]
    assert bars_of(drive(line, close, cross_prev="strict")["price_cross"]) == [17, 20, 22]
    assert bars_of(d["price_cross_after"]) == [17, 18, 21, 23]


def test_trap_13_only_the_selected_oscillator_runs():
    """The switch is an input: one call site runs on every bar, the other never. Its keys are NaN, it reads nothing
    (the volume is not read with the RSI switch, the source not without it), and running the other one on every bar
    as well would give the same values (a call site that runs on every bar does not depend on who reads it)."""
    o, h, l, c, v = walk(800, 18)
    m, rr = O.at(o, h, l, c, v), O.at(o, h, l, c, novolumedata=True)
    assert np.all(np.isnan(m["rsi"])) and all(np.all(np.isnan(rr[k])) for k in ("upper", "lower", "mfi"))
    assert not changed(m, O.at(o, h, l, c, v, src="open"))
    assert not changed(rr, O.at(o, h, l, c, v * 7 + 1, novolumedata=True))
    site_r, site_m = O.Rsi(14), O.Mfi(14)
    assert bits([site_r(float(x)) for x in c], rr["rsi"])
    assert bits([site_m(float(x), float(y)) for x, y in zip(m["tp"], v)], m["mfi"])
    assert same(rr["up_mode"], np.nan_to_num(rr["rsi"], nan=-1) >= 50)
    assert same(m["up_mode"], np.nan_to_num(m["mfi"], nan=-1) >= 50)


def test_trap_14_barssince():
    """0 on the event bar, na (-1) before the first event, raw_buy[1] on bar 0 is no event; O1 = K1 of the previous
    bar. "from_one" adds 1 to every counter and changes no label or alarm; "zero_before" (0 for na) labels the raw buy
    of 30 in ``scenario_w`` (O1 = 29 - 20 = 9 > K2 = 0) and confirms it on 31."""
    o, h, l, c, v = scenario_w()
    r = O.at(o, h, l, c, v)
    assert np.all(r["K1"][:20] == -1) and r["K1"][20] == 0 and r["K1"][29] == 9 and np.all(r["O1"][:21] == -1)
    assert r["O1"][21] == 0 and np.all(r["K2"][:38] == -1) and r["O2"][39] == 0
    one = O.at(o, h, l, c, v, bars_since="from_one")
    for k in INTS:
        assert same(one[k], np.where(r[k] >= 0, r[k] + 1, -1)), k
    assert changed(one, r) == list(INTS)
    zero = O.at(o, h, l, c, v, bars_since="zero_before")
    assert O.events(zero) == [(30, 1)] + O.events(r) and bars_of(zero["confirmed_buy"]) == [31] + CONF_BUY_W
    assert np.all(zero["K2"][:38] == 0)


def test_trap_15_the_label_filter_closed_form():
    """BUY = raw buy, v and w exist, w >= v + 2 (step 9), on 300 random lines driving the stage (every spacing
    occurs, w = v + 1 included); the "last_other" reading is w >= v + 1 and differs exactly on the w = v + 1 cases."""
    n_v1 = n_diff = 0
    for seed in range(300):
        line = random_line(200, seed)
        s, a = drive(line), drive(line, label_filter="last_other")
        B, S = labels_closed_form(s["raw_buy"], s["raw_sell"])
        assert same(s["BUY"], B) and same(s["SELL"], S), seed
        assert same(s["potential_buy"], B) and same(s["potential_sell"], S), seed
        B1, S1 = labels_closed_form(s["raw_buy"], s["raw_sell"], gap=1)
        assert same(a["BUY"], B1) and same(a["SELL"], S1), seed
        ev = O.raw_events(s)
        n_v1 += sum(1 for (x, sx), (y, sy) in zip(ev, ev[1:]) if sx != sy and y - x == 1)
        n_diff += int((B1 != B).sum() + (S1 != S).sum())
        assert same(drive(line, showsignalsk=False)["potential_buy"], B)
        assert not drive(line, showsignalsk=False)["BUY"].any()
    assert n_v1 > 100 and n_diff > 50


def test_trap_16_the_confirmed_closed_form():
    """Confirmed BUY = a raw buy on t - 1, v exists, and a raw sell on t with v < t - 2, or w >= v + 3 (step 10), on
    300 random lines; the label one bar later differs from it."""
    n_diff = 0
    for seed in range(300):
        line = random_line(200, 1000 + seed)
        s = drive(line)
        cb, cs = confirmed_closed_form(s["raw_buy"], s["raw_sell"])
        assert same(s["confirmed_buy"], cb) and same(s["confirmed_sell"], cs), seed
        sh = drive(line, confirmed="label_shift")
        assert same(sh["confirmed_buy"], lag(s["potential_buy"], False)), seed
        n_diff += int((sh["confirmed_buy"] != cb).sum() + (sh["confirmed_sell"] != cs).sum())
    assert n_diff > 50


def test_trap_17_labels_repeat_a_side():
    """The label stream of ``scenario_w`` has SELL 78 and SELL 113 in a row; on random lines both sides repeat."""
    o, h, l, c, v = scenario_w()
    sides = [s for _, s in O.events(O.at(o, h, l, c, v))]
    assert [-1, -1] == sides[3:5]
    reps = {1: 0, -1: 0}
    for seed in range(100):
        ev = [s for _, s in O.events(drive(random_line(300, 2000 + seed)))]
        for a, b in zip(ev, ev[1:]):
            if a == b:
                reps[a] += 1
    assert reps[1] > 5 and reps[-1] > 5


def test_trap_18_nothing_is_rounded():
    """``precision=2`` formats the display only: the line keeps every bit (most values are not on a 0.01 grid)."""
    o, h, l, c, v = walk(1000, 19)
    a = O.at(o, h, l, c, v)["at"][14:]
    a = a[a != 0.0]
    assert np.mean(np.abs(a * 100 - np.round(a * 100)) > 1e-6) > 0.9


def test_trap_19_the_data_start():
    """Two starts merge where the line ratchets past both runs' levels: from 14 bars after the later start the ATR
    and the MFI are the same, and the line agrees from the first bar where both runs take the candidate (an up-mode
    upT >= both previous lines, or a down-mode downT <= both); the labels agree once both runs have the same latest
    raw signals."""
    for seed in (20, 21, 22):
        o, h, l, c, v = walk(3000, seed)
        full = O.at_trace(o, h, l, c, v)
        s = 500
        part = O.at_trace(o[s:], h[s:], l[s:], c[s:], v[s:])
        for k in ("atr", "upT", "downT", "mfi", "upper", "lower"):
            assert same(part[k][14:], full[k][s + 14:]), (seed, k)
        assert not same(part["mfi"][13:14], full["mfi"][s + 13:s + 14])         # bar 0 of the later start
        m = O.merge_bar(full["at"][s:], part["at"])
        assert 14 <= m < 3000 - s - 100, seed
        pf, pp = full["p"][s:], part["p"]
        up, uT, dT = full["up_mode"][s:], full["upT"][s:], full["downT"][s:]
        takes = np.where(up, (uT >= pf) & (uT >= pp), (dT <= pf) & (dT <= pp))
        predicted = 14 + int(np.flatnonzero(takes[14:])[0])
        assert m == predicted, seed
        assert not np.array_equal(full["at"][s + m - 1], part["at"][m - 1])
        for k in O.KEYS:
            mk = O.merge_bar(full[k][s:], part[k])
            assert mk <= max(m + 3, 14) or k in ("K1", "K2", "O1", "O2", "BUY", "SELL", "potential_buy",
                                                 "potential_sell", "confirmed_buy", "confirmed_sell"), (seed, k)
            assert mk < 3000 - s - 50, (seed, k)


def test_trap_20_the_volume():
    """Only the ratio of the flows matters: doubling every volume (exact in binary) doubles the sums and leaves the MFI
    and everything after it unchanged bit for bit. A bar of volume 0 (an hour without a Binance kline) adds nothing
    to either sum, whatever its direction."""
    o, h, l, c, v = walk(1000, 23)
    base, dbl = O.at(o, h, l, c, v), O.at(o, h, l, c, v * 2)
    assert changed(base, dbl) == ["upper", "lower"] and bits(dbl["upper"], base["upper"] * 2)
    t = O.at_trace(o, h, l, c, v)
    k_up = int(np.flatnonzero(t["dtp"][300:] > 0)[0]) + 300          # a rising bar and a falling bar
    k_dn = int(np.flatnonzero(t["dtp"][300:] < 0)[0]) + 300
    v0 = v.copy()
    v0[[k_up, k_dn]] = 0.0
    t0 = O.at_trace(o, h, l, c, v0)
    for k in (k_up, k_dn):
        assert t0["flow_up"][k] == 0.0 and t0["flow_dn"][k] == 0.0 and t0["dtp"][k] == t["dtp"][k], k
    assert np.all(t0["lower"][k_dn:k_dn + 14] < t["lower"][k_dn:k_dn + 14])
    assert np.all(t0["upper"][k_up:k_up + 14] < t["upper"][k_up:k_up + 14])


def test_trap_21_nothing_else_no_lookahead():
    """No ``request.security``, no pivots, no higher timeframe, no ``ta.atr`` or ``ta.supertrend``: each bar reads only
    bars 0 .. t (section 5 checks it by truncation), and the oracle reads nothing but its arrays."""
    src = Path(O.__file__).read_text(encoding="utf-8").split("from __future__")[1]
    for token in ("security", "pivot", "lookahead", "barstate", "timeframe", "supertrend", "import tradeiq"):
        assert token not in src, token


# ───────────────────────────── 4. invariants, formulation, closed forms, sharpness ─────────────────────────────

@pytest.mark.parametrize("seed, p0, vol, df", [(24, 1500.0, 2.0, None), (25, 30000.0, 100.0, None),
                                               (26, 50.0, 0.3, 3), (27, 1500.0, 2.0, 2)])
def test_vectorised_formulation_and_invariants(seed, p0, vol, df):
    o, h, l, c, v = walk(2500, seed, p0, vol, df=df)
    for novol in (False, True):
        r = O.at(o, h, l, c, v, novolumedata=novol)
        q = np_at(o, h, l, c, v, novolumedata=novol)
        for k in O.KEYS:
            assert same(r[k], q[k]) and (k not in FLOATS or bits(r[k], q[k])), (novol, k)
        check_invariants(r)
        assert len(O.events(r)) > 20


def test_other_inputs():
    """Random inputs (no input has a range in the script): periods 1-60, multipliers 0-5, either switch, either show
    flag. The vectorised formulation agrees bit for bit and the invariants hold."""
    rng = np.random.default_rng(28)
    for i in range(16):
        p0 = float(rng.choice([50.0, 1500.0, 30000.0]))
        o, h, l, c, v = walk(700, 100 + i, p0=p0, vol=float(rng.uniform(0.1, 50) * p0 / 1500))
        ap = int(rng.integers(1, 61))
        coeff = float(np.round(rng.uniform(0.0, 5.0), 1))
        novol = bool(rng.integers(0, 2))
        show = bool(rng.integers(0, 2))
        r = O.at(o, h, l, c, v, ap=ap, coeff=coeff, novolumedata=novol, showsignalsk=show)
        q = np_at(o, h, l, c, v, ap=ap, coeff=coeff, novolumedata=novol, showsignalsk=show)
        for k in O.KEYS:
            assert same(r[k], q[k]), (i, ap, coeff, novol, k)
        check_invariants(r, show)
        assert first_value(r["atr"]) == ap, (i, ap)
        assert first_value(r["at"]) == ap and first_value(r["at2"]) == ap + 2, (i, ap)


def test_closed_forms_on_walks():
    """The closed forms of the labels and the alarms also hold end to end, on fat-tailed walks (which have raw
    signals two and three bars apart)."""
    near = {2: 0, 3: 0}
    for seed in range(29, 37):
        r = O.at(*walk(4000, seed, df=2))
        check_invariants(r)
        ev = O.raw_events(r)
        for (x, sx), (y, sy) in zip(ev, ev[1:]):
            if sx != sy and y - x in near:
                near[y - x] += 1
    assert near[2] >= 5 and near[3] >= 5                     # 14 and 16 on these seeds


def test_sharpness_of_the_deliberate_breaks():
    """The spec's section 10: each deliberate break changes the outputs on bars built for it (so a port making that
    mistake is caught): Wilder's ATR, high - low on bar 0, > at 50, the first level for nz, the w >= v + 1 filter, the
    Confirmed alarm as the label one bar later. Every other reading changes something too, except "from_one", which
    changes only the counters (trap 14)."""
    o, h, l, c, v = scenario_w()
    base = O.at(o, h, l, c, v)
    seen = {"atr_avg", "tr0", "switch_op", "at_seed", "label_filter", "confirmed"}
    assert "at" in changed(O.at(o, h, l, c, v, atr_avg="rma"), base)
    assert "at" in changed(O.at(o, h, l, c, v, tr0="hl"), base)
    cc = np.full(30, 1000.0)
    cc[10] = 1001.0
    vv = np.ones(30)
    vv[10], vv[11] = 1000.0, 1001.0
    b8 = from_close(cc, 3.5, vv)
    assert "at" in changed(O.at(*b8, switch_op=">"), O.at(*b8))
    assert "raw_buy" in changed(O.at(o, h, l, c, v, at_seed="first"), base)
    assert "BUY" in changed(O.at(o, h, l, c, v, label_filter="last_other"), base)
    assert "confirmed_buy" in changed(O.at(o, h, l, c, v, confirmed="label_shift"), base)
    # the others, each on bars where it bites
    w = walk(1500, 36)
    bw = O.at(*w)
    for k, val in (("sma_order", "running"), ("hlc3_order", "right"), ("sum_order", "running"),
                   ("mfi_bar0", "neither"), ("mfi_change", "close")):
        assert changed(O.at(*w, **{k: val}), bw), k
        seen.add(k)
    up = from_close(1000.0 + np.arange(40.0))
    assert changed(O.at(*up, div0="na"), O.at(*up))
    assert changed(O.at(o, h, l, c, v, cross_prev="strict"), base)
    assert "BUY" in changed(O.at(o, h, l, c, v, bars_since="zero_before"), base)
    assert changed(O.at(o, h, l, c, v, bars_since="from_one"), base) == list(INTS)
    flat = from_close(np.r_[np.full(20, 1000.0), 1000.0 + np.arange(1, 21)])
    assert changed(O.at(*flat, novolumedata=True, rsi_guard="reference"), O.at(*flat, novolumedata=True))
    seen |= {"div0", "cross_prev", "bars_since", "rsi_guard"}
    assert seen == set(O.READINGS) and {k for k, _ in ALTERNATIVES} == seen          # every reading is exercised


# ───────────────────────────── 5. truncation invariance ─────────────────────────────

@pytest.mark.parametrize("seed, p0, vol", [(37, 1500.0, 2.0), (38, 30000.0, 100.0)])
def test_truncation_invariance(seed, p0, vol):
    o, h, l, c, v = walk(700, seed, p0, vol)
    full = O.at_trace(o, h, l, c, v)
    ev = [t for t, _ in O.events(full)] + [t for t, _ in O.raw_events(full)]
    cuts = sorted({0, 1, 2, 13, 14, 15, 16, 17, 18, 100, 350, 699} | set(ev[:6]) | {t - 1 for t in ev[:6]} |
                  {t + 1 for t in ev[:6] if t + 1 < 700})
    for T in cuts:
        part = O.at_trace(o[:T + 1], h[:T + 1], l[:T + 1], c[:T + 1], v[:T + 1])
        for k in O.KEYS + O.EXTRA_KEYS:
            assert same(part[k], full[k][:T + 1]), (T, k)
    T = 300                                                          # other bars after T change nothing up to T
    rng = np.random.default_rng(seed)
    o2, h2, l2, c2, v2 = (x.copy() for x in (o, h, l, c, v))
    c2[T + 1:] = c2[T + 1:] * rng.uniform(0.8, 1.2, c.size - T - 1)
    h2[T + 1:] = np.maximum(h2[T + 1:], c2[T + 1:]) + 5.0
    l2[T + 1:] = np.minimum(l2[T + 1:], c2[T + 1:]) - 5.0
    v2[T + 1:] = rng.integers(0, 10 ** 6, c.size - T - 1)
    other = O.at_trace(o2, h2, l2, c2, v2)
    assert all(same(other[k][:T + 1], full[k][:T + 1]) for k in O.KEYS + O.EXTRA_KEYS)
    rr, rr2 = O.at(o, h, l, c, novolumedata=True), O.at(o2, h2, l2, c2, novolumedata=True)
    assert all(same(rr2[k][:T + 1], rr[k][:T + 1]) for k in O.KEYS)


# ───────────────────────────── 6. the real bars (load3, to 2026-11-13) ─────────────────────────────

END = "2026-11-13"                         # PREREG 3.3: nothing at or after it is loaded. load3's default end before
                                           # both freezes, written out so that these tests read the same bars after
DV = ("2021-01-01", END)                   # PREREG 3.1: every count or threshold that depends on the data is taken here
DATA_START = {"XAUUSDm": "2016-01-01", "BTCUSDm": "2018-01-01"}     # PREREG 2.1: the store month load3 reads from
TFS = ("1H", "4H", "1D")
YEARLY = {"1H": (20, 400), "4H": (5, 120), "1D": (0.5, 20)}         # labels a year on dv: a broad sanity band
CUT = "2021-06-15 12:00"                   # the truncation check: a cut inside dv
LATE = 365                                 # trap 19: a start this many days after the first bar


def check(ok, *what) -> None:
    """One check on the real bars, reported as pass or fail only (PREREG 3.4; 11, item 9). ``what`` names the series and
    the check (and dv counts): never a value, a bar, a date or a count from outside dv. (A bare ``assert`` on an
    expression holding arrays would let pytest print them, from the data start, when it fails.)"""
    if not bool(ok):
        raise pytest.fail.Exception("real bars, failed: " + " / ".join(map(str, what)), pytrace=False) from None


def passes(fn, *args, **kwargs) -> bool:
    """True when ``fn`` runs without an error (an assert inside it included). Its message, which could print bars or
    values from the data start, is dropped."""
    try:
        fn(*args, **kwargs)
    except Exception:  # noqa: BLE001
        return False
    return True


def real_bar_test(fn):
    """A real-bar test reports pass or fail only. Its ``check`` calls name what failed; any other error (an error of
    the oracle, of numpy or of the shim) is reported by its type alone, because its message could print a bar or a
    value from the data start. pytest's outcomes (a skip, a ``check``'s failure) are not ``Exception``s and pass
    through unchanged."""
    @functools.wraps(fn)
    def run(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as e:  # noqa: BLE001
            kind = type(e).__name__
        raise pytest.fail.Exception(f"real bars, failed: {fn.__name__} raised {kind} (its message is not shown)",
                                    pytrace=False) from None
    return run


def same_bits(a, b) -> bool:
    """``same``, and floats bit for bit (the sign of zero included)."""
    return same(a, b) and (np.asarray(a).dtype.kind != "f" or bits(a, b))


REAL_ENV = "TRADEIQ3_REAL_PORTS"       # the opt-in of the real-bar tests (run through heavy.sh, PREREG 3.6)


@pytest.fixture(scope="module")
def real():
    """Per symbol, the study's 1H / 4H / 1D bars from its data start to 2026-11-13 00:00 UTC (exclusive), through the
    shim: ``tradeiq3_market.load3(symbol, end="2026-11-13")`` and ``Context3(mk).bars(tf)``, with the dv decision mask
    (PREREG 3.1: the bars that close after 2021-01-01 00:00 and fill before 2026-11-13 00:00) and the volumes: gold
    its tick volume; BTC the Binance volume of the klines load3 set (``Context3.volume``, PREREG 2.3) and its tick
    volume (``Context3.volume(tf, source="tick")``). Only the arrays the tests read are kept; one symbol's M1 bars are
    in memory at a time."""
    if os.environ.get(REAL_ENV) != "1":
        pytest.skip(f"real bars: opt-in; run through heavy.sh with {REAL_ENV}=1 (the agents' memory lock, PREREG 3.6)")
    cache = {}

    def get(symbol):
        if symbol not in cache:
            cache.clear()
            start = DATA_START[symbol]
            months = set(store.available_months(symbol))
            if (2026, 11) not in months or (int(start[:4]), int(start[5:7])) not in months:
                pytest.skip(f"the tick store of {symbol} is not on this machine")
            try:
                mk = T3.load3(symbol, end=END)
            except FileNotFoundError:                             # a store month or a kline file is missing
                pytest.skip(f"the store or the Binance klines of {symbol} are not complete on this machine")
            iz = int(np.searchsorted(mk.t, T3.s_of(END), side="left"))
            ctx = T3.Context3(mk)
            rows = {}
            for tf in TFS:
                b = ctx.bars(tf)
                vols = {"tick": np.array(ctx.volume(tf, source="tick"), dtype=np.float64)}
                if symbol == T3.BTC:                              # the default source: load3's klines
                    vols = {"binance": np.array(ctx.volume(tf), dtype=np.float64), **vols}
                rows[tf] = NS(t=b.t.copy(), tc=b.tc.copy(), o=b.o.copy(), h=b.h.copy(), l=b.l.copy(),
                              c=b.c.copy(), complete=b.complete.copy(), vols=vols,
                              dv=(b.tc > T3.s_of(DV[0])) & (b.ex < iz))
            del ctx, mk
            cache[symbol] = rows
        return cache[symbol]
    return get


@pytest.mark.parametrize("symbol", [T3.GOLD, T3.BTC])
@real_bar_test
def test_real_bars(symbol, real):
    rows = real(symbol)
    z, d0 = T3.s_of(END), T3.s_of(DV[0])
    dv_years = (z - d0) / (365.25 * 86400)
    for tf, b in rows.items():
        dv = b.dv
        check(int(b.tc[-1]) <= z and bool(b.complete.all()), symbol, tf, "nothing after 2026-11-13")   # the cut
        i = int(np.searchsorted(b.tc, T3.s_of(CUT), side="right")) - 1
        check(0 <= i < len(b.c) - 1 and bool(dv[i]), symbol, tf, "the cut lies inside dv")
        s1 = int(np.searchsorted(b.t, b.t[0] + LATE * 86400))
        for source, vol in list(b.vols.items()) + [("rsi", None)]:
            what = (symbol, tf, source)
            novol = vol is None
            r = O.at(b.o, b.h, b.l, b.c, vol, novolumedata=novol)
            q = np_at(b.o, b.h, b.l, b.c, vol, novolumedata=novol)
            bad = [k for k in O.KEYS if not same_bits(r[k], q[k])]
            check(not bad, *what, f"keys that differ from the vectorised formulation: {bad}")
            check(passes(check_invariants, r), *what, "the invariants of L15-L41")
            for k, f in FIRST.items():
                if novol and k in ("upper", "lower", "mfi"):
                    check(np.all(np.isnan(r[k])), *what, k, "no MFI with the RSI switch")
                else:
                    check(first_value(r[k]) == f, *what, k, "the first value")
            if novol:
                check(first_value(r["rsi"]) == 14 and np.all(np.isfinite(r["rsi"][14:])), *what, "the RSI's values")
            else:
                # mfi is na only where both sums are 0; the other floats are numbers from their first bar
                check(np.array_equal(np.isnan(r["mfi"][13:]), (r["upper"][13:] == 0) & (r["lower"][13:] == 0)),
                      *what, "the MFI is na only where both sums are 0")
            for k in ("tr", "atr", "upT", "downT", "tp", "at", "at2"):
                check(np.all(np.isfinite(r[k][FIRST[k]:])), *what, k, "finite from the first value")
            per_year = int(((r["BUY"] | r["SELL"]) & dv).sum()) / dv_years
            lo, hi = YEARLY[tf]
            check(lo <= per_year <= hi, *what, f"labels a year on dv: {per_year:.1f}")
            part = O.at(b.o[:i + 1], b.h[:i + 1], b.l[:i + 1], b.c[:i + 1], None if novol else vol[:i + 1],
                        novolumedata=novol)
            check(all(same_bits(part[k], r[k][:i + 1]) for k in O.KEYS), *what, "a cut inside dv changes no value")
            # the oracle's "What the readings change on our bars": no oscillator is exactly 50 on any bar (reading 4
            # cannot bite); on dv nearly every raw signal follows a flat stretch (reading 11), the labels never repeat
            # a side (trap 17) and both MFI sums are never 0 together (reading 9)
            osc = r["rsi"] if novol else r["mfi"]
            check(not np.any(osc == 50.0), *what, "an oscillator of exactly 50")
            raw = (r["raw_buy"] | r["raw_sell"]) & dv
            a1, a3 = I.hist(r["at"], 1), I.hist(r["at"], 3)
            check(np.sum(raw & (a1 == a3)) >= 0.98 * raw.sum(), *what, "dv's raw signals after a flat stretch")
            sides = [side for t, side in O.events(r) if dv[t]]
            check(len(sides) > 30 and all(x != y for x, y in zip(sides, sides[1:])), *what,
                  "dv's labels alternate")
            if not novol:
                both0 = int(np.sum((r["upper"] == 0) & (r["lower"] == 0) & dv))
                check(both0 == 0, *what, f"dv bars with both MFI sums 0: {both0}")
                one = O.at(b.o, b.h, b.l, b.c, vol, bars_since="from_one")
                check(changed(one, r) == list(INTS), *what, "from_one changes the four counters and nothing else")
            # the data start (trap 19): a start one year after the first bar gives every key but the RSI (a Wilder
            # average) on every dv bar, and its line and its labels and alarms agree for good from a bar before dv
            late = O.at(b.o[s1:], b.h[s1:], b.l[s1:], b.c[s1:], None if novol else vol[s1:], novolumedata=novol)
            dv1 = dv[s1:]
            bad = [k for k in O.KEYS if k != "rsi" and not same_bits(r[k][s1:][dv1], late[k][dv1])]
            check(not bad, *what, f"a start one year later: keys that differ on dv: {bad}")
            for k in ("at", "BUY", "SELL", "confirmed_buy", "confirmed_sell"):
                m = O.merge_bar(r[k][s1:], late[k])
                check((k != "at" or m >= FIRST["at"]) and s1 + m < len(b.tc) and int(b.tc[s1 + m]) < d0, *what, k,
                      "a start one year later merges before dv")
