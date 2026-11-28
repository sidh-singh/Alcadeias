"""
Study 4's filters (``backtesting/research/tradeiq3_filters.py``, PREREG 5.1-5.5) on hand-made bars.

Study 2's names are handed on unchanged (the very arrays ``tradeiq2_filters.allow`` returns). The new filters are each
checked against a computation by hand: E200 (an EMA(200) seeded with the first value), E200-4H / E200-1D (the last
CLOSED higher bar, as study 2's F2), ADX20 / ADX20GE, D50 with its readings (b) and (c), STH (port A's Supertrend
(10, 3) of the last closed higher bar), VOL (the context's volume, refused on BTC unless the shim's ``Context3`` reads
it), O50, HF200 and the AG filters. Also: strict comparisons and "a value that does not exist allows neither side"
(5.2); the timeframes (5.1); CF and the C1 extras (5.4); the entry gate (5.5); the warm-up series of 3.5; no
look-ahead (a market cut at a time, its end at the cut, gives the same masks on its complete bars; FS on the bars that
read the same weekly bar, as the module docstring's FS weekly row says); the cache and the read-only arrays. The
plan's tables (3.5, 5.3, 5.4 and the row tables of 6.1-6.11) are read back, so that every name here is the plan's.

Synthetic markets only: no store, no Binance file, no run of a rule (PREREG 3.3); BTC's Binance volume is synthetic
klines set on a synthetic market, as ``set_klines3`` would set them. They end in 2020, before the hold-out start of
studies 1 and 2, so their guards pass whether or not those studies are frozen.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pytest

from backtesting.research import tradeiq_ind as I
from backtesting.research import tradeiq_market as TM
from backtesting.research import tradeiq2_filters as F2
from backtesting.research import tradeiq2_ind_coil as COIL
from backtesting.research import tradeiq2_market as M
from backtesting.research import tradeiq3_filters as F3
from backtesting.research import tradeiq3_ind_pmax as PM
from backtesting.research import tradeiq3_ind_ppst as PP
from backtesting.research import tradeiq3_ind_st as ST
from backtesting.research import tradeiq3_market as T3

DAY = 86400
PLAN = Path(__file__).resolve().parents[1] / "backtest_results" / "tradeiq_supertrend" / "PREREG.md"


# ───────────────────────────── synthetic markets ─────────────────────────────

def walk(days, seed, start, weekends, ticks):
    """M1 bars of a random walk on swings of about seven weeks whose size varies over four months (trends and quiet
    stretches), so that every line of every timeframe (the 1D SMA(200) included, after 200 days) changes sides and
    ADX(14, 14) crosses 20 on every timeframe. ``weekends``: shut from Friday 21:00 to Sunday 23:00 UTC as gold is, so
    that each Sunday stub (60 M1 bars) is merged into Monday's 1D bar. ``ticks``: tick counts from 1 to 59 (a tick
    volume that varies), else 1 per M1 bar."""
    rng = np.random.default_rng(seed)
    t = TM.s_of(start) + 60 * np.arange(days * 1440, dtype=np.int64)
    if weekends:
        wd = (t // DAY + 3) % 7                                    # 0 = Monday (1970-01-01 was a Thursday)
        tod = t % DAY
        shut = ((wd == 4) & (tod >= 21 * 3600)) | (wd == 5) | ((wd == 6) & (tod < 23 * 3600))
        t = t[~shut]
    n = len(t)
    x = (t - t[0]) / DAY
    size = 10.0 + 140.0 * 0.5 * (1.0 + np.sin(2.0 * np.pi * x / 120.0))
    swing = size * np.sin(2.0 * np.pi * x / 47.0)
    drift = np.repeat(rng.normal(0.0, 0.003, n // 2880 + 1), 2880)[:n]
    c = 3000.0 + swing + np.cumsum(drift + rng.normal(0.0, 0.2, n))
    o = np.concatenate(([c[0]], c[:-1]))
    h = np.maximum(o, c) + np.abs(rng.normal(0.0, 0.3, n))
    l = np.minimum(o, c) - np.abs(rng.normal(0.0, 0.3, n))
    v = rng.integers(1, 60, n).astype(np.float64) if ticks else np.ones(n)
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "spread_mean": np.full(n, 0.2), "n": v}


def flat_then_walk(days, flat_days, seed, start):
    """Around the clock: every price exactly 1024.0 (a power of two, so that every average of it is exactly 1024.0)
    for ``flat_days``, then a random walk from there; one tick per M1 bar (a constant volume)."""
    rng = np.random.default_rng(seed)
    t = TM.s_of(start) + 60 * np.arange(days * 1440, dtype=np.int64)
    n, k = len(t), flat_days * 1440
    c = np.full(n, 1024.0)
    c[k:] = 1024.0 + np.cumsum(rng.normal(0.0, 0.2, n - k))
    o = np.concatenate(([c[0]], c[:-1]))
    up, dn = np.abs(rng.normal(0.0, 0.3, n)), np.abs(rng.normal(0.0, 0.3, n))
    up[:k] = dn[:k] = 0.0
    return {"t": t, "o": o, "h": np.maximum(o, c) + up, "l": np.minimum(o, c) - dn, "c": c,
            "spread_mean": np.full(n, 0.2), "n": np.ones(n)}


def cut(m1, end_s):
    """The M1 bars before ``end_s``."""
    i = int(np.searchsorted(m1["t"], end_s, side="left"))
    return {k: v[:i] for k, v in m1.items()}


def without(m1, start, end):
    """The M1 bars outside [start, end): a short or closed day."""
    t = m1["t"]
    keep = (t < TM.s_of(start)) | (t >= TM.s_of(end))
    return {k: v[keep] for k, v in m1.items()}


GOLD_M1 = walk(430, 7, "2019-03-04", weekends=True, ticks=True)     # 2019-03-04 is a Monday; ends 2020-05-07
BTC_M1 = walk(120, 11, "2019-06-03", weekends=False, ticks=False)   # around the clock; ends 2019-10-01


@pytest.fixture(scope="module")
def gold():
    return M.Context(M.TMarket2("XAUUSDm", GOLD_M1))


@pytest.fixture(scope="module")
def btc():
    return M.Context(M.TMarket2("BTCUSDm", BTC_M1))


def with_klines(mk):
    """``mk`` with synthetic Binance 1h klines over its hours, set on the market as ``set_klines3`` sets them (nothing
    is loaded): a volume that varies, and one hour without a kline (volume 0)."""
    hours = (int(mk.t[0]) // 3600) * 3600 + 3600 * np.arange((int(mk.t[-1]) - int(mk.t[0])) // 3600 + 1)
    hours = np.delete(hours.astype(np.int64), 500)
    vol = 400.0 + 390.0 * np.sin(np.arange(len(hours)) / 5.0) + (np.arange(len(hours)) % 7)
    mk._binance = {"t": hours, "volume": vol, "off_hour": np.zeros(len(hours), bool)}
    mk.klines = {"root": "synthetic", "last_day": "2019-09-30"}
    return mk


@pytest.fixture(scope="module")
def btc3():
    """The shim's ``Context3`` on the same BTC bars, with synthetic klines (``with_klines``)."""
    return T3.Context3(with_klines(T3.TMarket3("BTCUSDm", BTC_M1)))


@pytest.fixture(scope="module")
def flat():
    return M.Context(M.TMarket2("XAUUSDm", flat_then_walk(40, 20, 5, "2019-01-07")))


class Ctx3(M.Context):
    """What the shim's ``Context3`` does with filters (PREREG 4.1): its ``allow`` goes to ``tradeiq3_filters`` and its
    ``volume`` is its own (for BTC the Binance klines the loader set; here a synthetic series per timeframe)."""

    def __init__(self, mk, vol_of):
        super().__init__(mk)
        self._vol_of = vol_of

    def allow(self, tf, name):
        return F3.allow(self, tf, name)

    def volume(self, tf, source="auto"):
        return self._vol_of(self, tf)


def last_closed(hb, b):
    """Per bar of ``b``: the index of the last bar of ``hb`` CLOSED at its close (-1 before the first)."""
    return np.searchsorted(hb.tc, b.tc, side="right") - 1


def read(values, k, default=np.nan):
    """``values[k]`` where k >= 0, else ``default``."""
    v = np.asarray(values, np.float64)
    return np.where(k >= 0, v[np.maximum(k, 0)], default)


def plain_ema(x, n):
    """Pine's ``ta.ema`` seeded with the first value, written out: e[0] = x[0], then a * x + (1 - a) * e[t - 1]."""
    a = 2.0 / (n + 1.0)
    out = np.empty(len(x))
    out[0] = x[0]
    for i in range(1, len(x)):
        out[i] = a * x[i] + (1.0 - a) * out[i - 1]
    return out


def sides(x, y):
    with np.errstate(invalid="ignore"):
        return np.asarray(x, float) > y, np.asarray(x, float) < y


# ───────────────────────────── names, timeframes, the sets of 5.4 ─────────────────────────────

def test_names_timeframes_and_where_each_filter_is_defined(gold):
    assert F3.TIMEFRAMES == ("1H", "4H", "1D")
    assert F3.NAMES == F3.FILTERS + ("F3", "LO") and F3.STUDY2 == F2.FILTERS
    assert F3.available("1H") == F3.FILTERS
    assert F3.available("4H") == tuple(n for n in F3.FILTERS if n not in ("E200-4H", "F2-4H"))
    assert F3.available("1D") == tuple(n for n in F3.FILTERS if n not in ("E200-4H", "E200-1D", "F2-4H", "F2-1D",
                                                                           "STH"))
    for tf in ("M5", "M15", "1W", "2H"):                           # 5.1: only 1H, 4H and 1D, study 2's names included
        for name in ("F0", "F1", "E200", "STH"):
            with pytest.raises(ValueError):
                F3.allow(gold, tf, name)
        with pytest.raises(ValueError):
            F3.available(tf)
        with pytest.raises(ValueError):
            F3.CF(tf)
    for tf, name in (("4H", "E200-4H"), ("1D", "E200-4H"), ("1D", "E200-1D"), ("1D", "STH"), ("4H", "F2-4H"),
                     ("1D", "F2-4H"), ("1D", "F2-1D")):
        with pytest.raises(ValueError):
            F3.allow(gold, tf, name)
        with pytest.raises(ValueError):
            F3.series_of(name, tf)
    for name in ("F9", "HULL", "E50", "e200", "D50D", "AG-AT", "SNP"):
        with pytest.raises(ValueError):
            F3.allow(gold, "4H", name)


def test_cf_and_the_c1_extras(gold):
    assert F3.CF("1H") == ("F0", "E200", "F1", "F2-4H", "ADX20", "D50", "STH")
    assert F3.CF("4H") == ("F0", "E200", "F1", "F2-1D", "ADX20", "D50", "STH")
    assert F3.CF("1D") == ("F0", "E200", "F1", "ADX20", "D50")
    assert sum(len(F3.CF(tf)) for tf in F3.TIMEFRAMES) == 19                    # 19 slots per side, 38 rows (5.4)
    assert F3.c1_extras("1H") == ("E200-4H", "E200-1D", "F2-1D") and F3.c1_extras("4H") == ("E200-1D",)
    assert F3.c1_extras("1D") == () and 2 * sum(len(F3.c1_extras(tf)) for tf in F3.TIMEFRAMES) == 8
    for tf in F3.TIMEFRAMES:                                                    # every slot can be built
        for name in F3.CF(tf) + F3.c1_extras(tf):
            assert name in F3.available(tf)
            al, ash = F3.allow(gold, tf, name)
            assert al.dtype == np.bool_ and al.shape == ash.shape == (len(gold.bars(tf)),)


# ───────────────────────────── study 2's names, handed on ─────────────────────────────

@pytest.mark.parametrize("tf,name", [("1H", "F0"), ("4H", "F0"), ("1D", "F0"), ("1H", "F1"), ("4H", "F1"),
                                     ("1D", "F1"), ("1H", "F2-4H"), ("1H", "F2-1D"), ("4H", "F2-1D"), ("1H", "F3"),
                                     ("1D", "F3"), ("4H", "LO"), ("1H", "FR"), ("4H", "FR"), ("1D", "FR"),
                                     ("4H", "FS")])
def test_study_2s_names_are_handed_to_tradeiq2_filters_unchanged(gold, btc, tf, name):
    for ctx in (gold, btc):
        mine, theirs = F3.allow(ctx, tf, name), F2.allow(ctx, tf, name)
        assert mine[0] is theirs[0] and mine[1] is theirs[1]


def test_a_shim_like_context_sends_allow_here_without_recursion(btc):
    ctx = Ctx3(btc.mk, lambda c, tf: 1000.0 + 999.0 * np.sin(np.arange(len(c.bars(tf))) / 3.0))
    a1, s1 = ctx.allow("4H", "F1")                                             # study 2's name, through Context3
    a2, s2 = F2.allow(btc, "4H", "F1")
    assert np.array_equal(a1, a2) and np.array_equal(s1, s2)
    for tf in ("1H", "4H"):
        al, ash = ctx.allow(tf, "STH")
        assert al.any() and ash.any() and not (al & ash).any()


# ───────────────────────────── the new filters, by hand ─────────────────────────────

def test_e200_is_the_close_against_its_ema200_seeded_with_the_first_value(gold):
    for tf in F3.TIMEFRAMES:
        b = gold.bars(tf)
        e = plain_ema(b.c, 200)
        assert np.array_equal(F3.ema_line(gold, tf, 200), e) and e[0] == b.c[0]        # the first-value seed
        al, ash = F3.allow(gold, tf, "E200")
        want_l, want_s = sides(b.c, e)
        assert np.array_equal(al, want_l) and np.array_equal(ash, want_s)
        assert not al[0] and not ash[0]                                        # bar 0: the close is its own EMA
        assert al.any() and ash.any() and not (al & ash).any()
        # an SMA seed would be another filter: the EMA of this module is not it (5.2: the first value)
        assert not np.array_equal(F3.ema_line(gold, tf, 200)[199:], I.ema(b.c, 200, seed="sma")[199:])


@pytest.mark.parametrize("tf,name,htf", [("1H", "E200-4H", "4H"), ("1H", "E200-1D", "1D"), ("4H", "E200-1D", "1D")])
def test_e200_of_a_higher_timeframe_reads_its_last_closed_bar(gold, tf, name, htf):
    b, hb = gold.bars(tf), gold.bars(htf)
    e = plain_ema(hb.c, 200)
    k = last_closed(hb, b)
    want_l = (k >= 0) & (read(hb.c, k) > read(e, k))
    want_s = (k >= 0) & (read(hb.c, k) < read(e, k))
    al, ash = F3.allow(gold, tf, name)
    assert np.array_equal(al, want_l) and np.array_equal(ash, want_s)
    assert al.any() and ash.any()
    assert not al[k < 0].any() and not ash[k < 0].any()                       # before the first closed higher bar
    # a bar that closes inside a higher bar reads the higher bar before it, never the forming one
    inside = np.flatnonzero(((b.tc % (14400 if htf == "4H" else DAY)) != 0) & (k >= 0))
    assert len(inside) > 100 and np.all(hb.tc[k[inside]] < b.tc[inside]) and np.all(hb.tc[k[inside] + 1] > b.tc[inside])
    ahead = np.searchsorted(hb.t, b.t, side="right") - 1                      # the forming bar: a look-ahead reading
    assert not np.array_equal(al, (ahead >= 0) & (read(hb.c, ahead) > read(e, ahead)))
    # built as study 2's F2: htf_sides on the EMA's sides
    up, dn = sides(hb.c, e)
    a2, s2 = F2.htf_sides(hb, b, up, dn)
    assert np.array_equal(al, a2) and np.array_equal(ash, s2)


def test_adx20_allows_both_sides_above_20_and_adx20ge_at_or_above(gold):
    for tf in F3.TIMEFRAMES:
        b = gold.bars(tf)
        a = COIL.adx(b.h, b.l, b.c, 14, 14)
        al, ash = F3.allow(gold, tf, "ADX20")
        gl, gs = F3.allow(gold, tf, "ADX20GE")
        with np.errstate(invalid="ignore"):
            assert np.array_equal(al, a > 20.0) and np.array_equal(gl, a >= 20.0)
        assert np.array_equal(al, ash) and np.array_equal(gl, gs) and al is not ash
        assert not (al & ~gl).any()
        assert np.isnan(a[:27]).all() and not gl[:27].any()                    # ADX from bar 27 (3.5)
        assert al.any() and (~al[27:]).any()


def test_d50_is_the_decision_close_against_the_daily_ema50_and_its_readings_b_and_c(gold):
    d = gold.bars("1D")
    e = plain_ema(d.c, 50)
    prev = np.concatenate(([np.nan], e[:-1]))
    for tf in F3.TIMEFRAMES:
        b = gold.bars(tf)
        k = np.arange(len(b)) if tf == "1D" else last_closed(d, b)           # on 1D rows: the signal bar itself
        if tf == "1D":
            assert np.array_equal(k, last_closed(d, b))
        ek, ck, pk = read(e, k), read(d.c, k), read(prev, k)
        with np.errstate(invalid="ignore"):
            want = {"D50": (b.c > ek, b.c < ek),                               # (a) the decision close
                    "D50B": ((k >= 0) & (ck > ek), (k >= 0) & (ck < ek)),        # (b) the daily close
                    "D50C": (ek > pk, ek < pk)}                                # (c) the slope of the daily EMA
        for name, (wl, ws) in want.items():
            al, ash = F3.allow(gold, tf, name)
            assert np.array_equal(al, wl) and np.array_equal(ash, ws), (tf, name)
            assert al.any() and ash.any() and not (al & ash).any()
            assert not (al[k < 0] | ash[k < 0]).any()                          # before the first closed 1D bar
        dl, ds = F3.allow(gold, tf, "D50C")
        assert not (dl[k < 1] | ds[k < 1]).any()                               # no slope before the second 1D bar
        if tf != "1D":
            assert not np.array_equal(F3.allow(gold, tf, "D50")[0], F3.allow(gold, tf, "D50B")[0])
    # on 1D rows (a) and (b) are one filter
    assert np.array_equal(F3.allow(gold, "1D", "D50")[0], F3.allow(gold, "1D", "D50B")[0])
    # and (c) equals (b) wherever rounding does not decide: an EMA rises exactly when the close is above it
    # (EMA[k] - EMA[k-1] = a (c[k] - EMA[k-1]) and c[k] - EMA[k] = (1 - a)(c[k] - EMA[k-1]))
    assert np.mean(F3.allow(gold, "4H", "D50B")[0] == F3.allow(gold, "4H", "D50C")[0]) > 0.999


@pytest.mark.parametrize("tf,htf", [("1H", "4H"), ("4H", "1D")])
def test_sth_is_port_as_supertrend_10_3_on_the_last_closed_higher_bar(gold, tf, htf):
    b, hb = gold.bars(tf), gold.bars(htf)
    out = ST.st(hb.o, hb.h, hb.l, hb.c, periods=10, multiplier=3.0)
    valid = np.isfinite(out["line"])
    assert not valid[:9].any() and valid[9:].all()                            # the line from bar 9 (ATR(10))
    assert (out["trend"][:9] == 1).all()                                       # the port's start value, not a verdict
    k = last_closed(hb, b)
    ok = (k >= 0) & read(valid, k, 0.0).astype(bool)
    tr = read(out["trend"], k, 0.0)
    al, ash = F3.allow(gold, tf, "STH")
    assert np.array_equal(al, ok & (tr == 1)) and np.array_equal(ash, ok & (tr == -1))
    first = int(np.searchsorted(b.tc, hb.tc[9], side="left"))                 # the first bar that can read bar 9
    assert not al[:first].any() and not ash[:first].any() and (al[first] or ash[first])
    assert al.any() and ash.any()
    # the forming higher bar is never read: reading it (a look-ahead) would give another mask
    ahead = np.searchsorted(hb.t, b.t, side="right") - 1
    assert not np.array_equal(al, read(valid, ahead, 0.0).astype(bool) & (read(out["trend"], ahead, 0.0) == 1))


@pytest.mark.parametrize("name,script", [("AG-ST", "ST"), ("AG-PPST", "PPST"), ("AG-PMAX", "PMAX")])
def test_ag_filters_are_the_scripts_direction_on_the_same_timeframe(gold, name, script):
    for tf in F3.TIMEFRAMES:
        b = gold.bars(tf)
        if script == "ST":
            out = ST.st(b.o, b.h, b.l, b.c, periods=10, src="hl2", multiplier=3.0, change_atr=True)
            d, line = out["trend"], out["line"]
        elif script == "PPST":
            out = PP.ppst(b.o, b.h, b.l, b.c, prd=2, factor=3.0, pd=10)
            d, line = out["trend"], out["tsl"]
        else:
            out = PM.pmax(b.o, b.h, b.l, b.c, src="hl2", periods=10, multiplier=3.0, mav="EMA", length=10)
            d, line = out["dir"], out["pmax"]
        ok = np.isfinite(line)
        al, ash = F3.allow(gold, tf, name)
        assert np.array_equal(al, ok & (d == 1)) and np.array_equal(ash, ok & (d == -1))
        f = int(np.argmax(ok))
        assert f >= 9 and not al[:f].any() and not ash[:f].any() and (al[f] or ash[f])
        assert np.array_equal(al | ash, ok) and al.any() and ash.any()
        dd = F3.direction(gold, tf, script)
        assert np.array_equal(np.isnan(dd), ~ok) and np.array_equal(dd[ok], d[ok].astype(float))


def test_vol_is_the_bars_volume_above_its_sma20_on_the_contexts_volume(gold, btc):
    for tf in F3.TIMEFRAMES:
        v = gold.bars(tf).vol                                                  # gold: tick volume (2.3)
        assert np.array_equal(gold.volume(tf), v)
        m = I.sma(v, 20)
        al, ash = F3.allow(gold, tf, "VOL")
        with np.errstate(invalid="ignore"):
            assert np.array_equal(al, v > m) and np.array_equal(ash, al) and al is not ash
        assert np.isnan(m[:19]).all() and not al[:19].any()                    # the mean from bar 19
        assert al.any() and (~al[19:]).any()
    # BTC reads the context's volume (the shim's Binance series), never the bars' tick volume: this market's tick
    # volume is constant (one tick a minute), so on it VOL would allow nothing
    ctx = Ctx3(btc.mk, lambda c, tf: 50.0 + 49.0 * np.cos(np.arange(len(c.bars(tf))) * 0.7))
    for tf in F3.TIMEFRAMES:
        tick = btc.bars(tf).vol
        assert (tick[:-1] == tick[0]).all()
        v = ctx.volume(tf)
        al, _ = F3.allow(ctx, tf, "VOL")
        with np.errstate(invalid="ignore"):
            assert np.array_equal(al, v > I.sma(v, 20))
        assert al.any() and (~al[19:]).any()


class WouldLoad(Exception):
    """Raised by a test context's own ``_binance``: study 2's ``Context.volume`` reached it."""


def test_vol_on_btc_reads_the_shims_binance_volume_and_refuses_every_other_path(btc3):
    # the shim's Context3: VOL is the Binance volume above its SMA(20), the bar included (2.3), as a read-only copy
    for tf in F3.TIMEFRAMES:
        v = np.asarray(btc3.volume(tf))
        tick = btc3.bars(tf).vol                                               # one tick a minute: constant
        assert (tick[:-1] == tick[0]).all() and not np.array_equal(v, tick)
        got = F3.volume(btc3, tf)
        assert np.array_equal(got, v) and not np.shares_memory(got, v) and not got.flags.writeable
        al, ash = F3.allow(btc3, tf, "VOL")
        with np.errstate(invalid="ignore"):
            assert np.array_equal(al, v > I.sma(v, 20)) and np.array_equal(ash, al) and al is not ash
        assert al.any() and (~al[19:]).any()
    assert (btc3.volume("1H") == 0.0).sum() == 1                               # the hour without a kline

    # every context whose study 2 Context.volume would call a _binance other than the shim's is refused before it
    # runs: study 2's own would load the klines with study 1's loader, outside the shim's guard (3.3). The market holds
    # synthetic klines, so that even a broken guard could load nothing.
    class Sub(M.Context):
        pass

    class Injecting(M.Context):
        def _binance(self, tf):
            raise WouldLoad(tf)

    class Injecting3(T3.Context3):
        def _binance(self, tf):
            raise WouldLoad(tf)

    mk2 = with_klines(M.TMarket2("BTCUSDm", BTC_M1))
    for ctx in (M.Context(mk2), Sub(mk2), Injecting(mk2), Injecting3(btc3.mk)):
        for tf in F3.TIMEFRAMES:
            with pytest.raises(TypeError):
                F3.allow(ctx, tf, "VOL")
            with pytest.raises(TypeError):
                F3.volume(ctx, tf)
        assert not ctx.cache                                                   # no volume, line or filter kept
    # a Context3 subclass that keeps the shim's _binance reads the same volume
    class Keeps3(T3.Context3):
        pass

    assert np.array_equal(F3.allow(Keeps3(btc3.mk), "4H", "VOL")[0], F3.allow(btc3, "4H", "VOL")[0])


def test_o50_is_rsi14_against_50(gold):
    for tf in F3.TIMEFRAMES:
        b = gold.bars(tf)
        r = I.rsi(b.c, 14)
        al, ash = F3.allow(gold, tf, "O50")
        wl, ws = sides(r, 50.0)
        assert np.array_equal(al, wl) and np.array_equal(ash, ws)
        assert np.isnan(r[:14]).all() and not (al[:14] | ash[:14]).any()       # RSI from bar 14
        assert al.any() and ash.any()


def test_hf200_is_the_close_against_the_hull_average_of_200(gold):
    for tf in F3.TIMEFRAMES:
        c = gold.bars(tf).c
        # the Hull arithmetic at length 200 equals tradeiq_ind.hma(close, 200), bit for bit (5.3)
        hull = I.wma(2.0 * I.wma(c, 100) - I.wma(c, 200), 14)
        assert np.array_equal(hull, I.hma(c, 200), equal_nan=True)
        assert np.array_equal(F3.hma_line(gold, tf), hull, equal_nan=True)
        assert np.isnan(hull[:212]).all() and np.isfinite(hull[212:]).all()  # WMA(200) from 199, then WMA(14)
        al, ash = F3.allow(gold, tf, "HF200")
        wl, ws = sides(c, hull)
        assert np.array_equal(al, wl) and np.array_equal(ash, ws)
        assert not (al[:212] | ash[:212]).any() and al.any() and ash.any()


# ───────────────────────────── 5.2: strict, and nothing without a value ─────────────────────────────

def test_comparisons_are_strict_and_a_missing_value_allows_neither_side():
    x = np.array([1.0, 2.0, 3.0, np.nan, 2.0, 2.0])
    line = np.array([2.0, 2.0, 2.0, 2.0, np.nan, 2.0 + 1e-12])
    al, ash = F3.line_sides(x, line)
    assert al.tolist() == [False, False, True, False, False, False]
    assert ash.tolist() == [True, False, False, False, False, True]
    al, ash = F3.line_sides(np.array([49.9, 50.0, 50.1, np.nan]), 50.0)        # a level (O50)
    assert al.tolist() == [False, False, True, False] and ash.tolist() == [True, False, False, False]
    ok, ok2 = F3.level_both(np.array([19.9, 20.0, 20.1, np.nan]), 20.0)        # ADX20
    assert ok.tolist() == [False, False, True, False] and ok2.tolist() == ok.tolist() and ok is not ok2
    ok, _ = F3.level_both(np.array([19.9, 20.0, 20.1, np.nan]), 20.0, inclusive=True)    # ADX20GE
    assert ok.tolist() == [False, True, True, False]


def test_the_levels_of_adx20_adx20ge_and_o50_are_read_as_the_plan_says(flat):
    """ADX exactly 20 allows ADX20GE only; RSI exactly 50 allows neither side of O50. The lines are hand-made and
    placed in a fresh context's cache before the filters read them."""
    ctx = M.Context(flat.mk)
    n = len(ctx.bars("4H"))
    level = np.resize(np.array([np.nan, 19.0, 20.0, 21.0]), n)
    ctx.get("filter3_line", "4H", {"line": "ADX", "di": 14, "adx": 14}, lambda: level)
    ctx.get("filter3_line", "4H", {"line": "RSI", "n": 14}, lambda: level + 30.0)
    al, ash = F3.allow(ctx, "4H", "ADX20")
    assert al[:4].tolist() == [False, False, False, True] and np.array_equal(al, ash)
    gl, gs = F3.allow(ctx, "4H", "ADX20GE")
    assert gl[:4].tolist() == [False, False, True, True] and np.array_equal(gl, gs)
    ol, os_ = F3.allow(ctx, "4H", "O50")
    assert ol[:4].tolist() == [False, False, False, True] and os_[:4].tolist() == [False, True, False, False]


def test_a_close_exactly_on_its_line_allows_neither_side(flat):
    b = flat.bars("1H")
    k = int(np.searchsorted(b.t, b.t[0] + 20 * DAY))                          # the flat 1H bars: 0 .. k - 1
    assert k == 480 and (b.c[:k] == 1024.0).all() and (b.c[k + 5:] != 1024.0).all()
    assert (F3.ema_line(flat, "1H", 200)[:k] == 1024.0).all()
    al, ash = F3.allow(flat, "1H", "E200")
    assert not (al[:k] | ash[:k]).any() and al[k:].any() and ash[k:].any()
    hull = F3.hma_line(flat, "1H")
    assert (hull[212:k] == 1024.0).all()
    al, ash = F3.allow(flat, "1H", "HF200")
    assert not (al[:k] | ash[:k]).any() and (al[k:] | ash[k:]).any()
    for tf in F3.TIMEFRAMES:                                                   # a constant volume is never above
        v = flat.bars(tf).vol                                                  # its own mean
        assert (v[:-1] == v[0]).all()
        al, ash = F3.allow(flat, tf, "VOL")
        assert not al[:-1].any() and not ash[:-1].any()


# ───────────────────────────── 5.5: how a filter applies ─────────────────────────────

def test_the_gates_are_study_2s_and_a_filter_never_closes_a_trade(gold):
    assert F3.gate_entries is F2.gate_entries and F3.gate_orders is F2.gate_orders
    assert F3.as_state_filter is F2.as_state_filter and F3.fill_masks is F2.fill_masks
    assert F3.combine is F2.combine and F3.htf_sides is F2.htf_sides
    b = gold.bars("4H")
    rng = np.random.default_rng(2)
    bars = np.sort(rng.choice(np.arange(len(b) - 5), 300, replace=False))
    side = rng.choice([-1, 1], 300)
    E = M.entries(bars, side, stop_dist=2.0, exit_bar=bars + 3)
    for row_side in F3.SIDES:
        al, ash = F3.allow_side(gold, "4H", "D50", row_side)
        G = F3.gate_entries(E, al, ash)
        keep = np.where(side == 1, al[bars], ash[bars])
        assert 0 < len(G) < len(E) and np.array_equal(G.bar, bars[keep])
        # the kept entries are untouched: their own exits stay, no exit is added or filtered
        for f in ("side", "exit_bar", "stop_dist"):
            assert np.array_equal(getattr(G, f), getattr(E, f)[keep], equal_nan=True)
        if row_side == "LO":
            assert (G.side == 1).all() and not ash.any() and not ash.flags.writeable
        else:
            assert (G.side == -1).any()
    assert F3.allow_side(gold, "4H", "D50", "LS")[0] is F3.allow(gold, "4H", "D50")[0]
    assert F3.allow_side(gold, "4H", "D50", "LO")[0] is F3.allow(gold, "4H", "D50")[0]
    with pytest.raises(ValueError):
        F3.allow_side(gold, "4H", "D50", "SO")


# ───────────────────────────── no look-ahead, the cache ─────────────────────────────

@pytest.mark.parametrize("end,weekend", [("2020-01-01", False), ("2020-01-08 13:30", False),
                                         ("2020-01-04 00:00", True), ("2020-01-05 12:00", True)])
def test_removing_later_bars_changes_no_earlier_value(gold, end, weekend):
    """A market cut at ``end``, its end at the cut as ``load3`` sets it, gives every filter the same masks on its
    complete bars. FS is compared on the bars that read the same weekly bar in both markets (``fs_week``): a cut inside
    gold's weekend (Saturday 00:00, Sunday 12:00) leaves that week unclosed (the module docstring, 5.2: FS's weekly
    row), so the week's last 4H and 1D bars read the week before it there, and nowhere else."""
    s = TM.s_of(end)
    short = M.Context(M.TMarket2("XAUUSDm", cut(GOLD_M1, s), s))
    for tf in F3.TIMEFRAMES:
        bs, bf = short.bars(tf), gold.bars(tf)
        n = int(np.count_nonzero(bs.complete))                                 # the complete bars of the cut market
        assert bs.complete[:n].all() and n > 200 and bs.tc[n - 1] <= s
        assert np.array_equal(bs.t[:n], bf.t[:n]) and np.array_equal(bs.c[:n], bf.c[:n])
        assert np.array_equal(bs.vol[:n], bf.vol[:n])
        ws, wf = F3.fs_week(short, tf)[:n], F3.fs_week(gold, tf)[:n]
        same = ws == wf
        last = len(short.bars("1W")) - 1                                     # the cut market's last week
        assert (wf[~same] == last).all() and (ws[~same] == last - 1).all()
        assert (~same).any() == (weekend and tf != "1H")                     # gold's Friday 1H bars close by 21:00
        for name in F3.available(tf):
            ls, ss = F3.allow(short, tf, name)
            lf, sf = F3.allow(gold, tf, name)
            keep = same if name == "FS" else np.ones(n, bool)
            assert np.array_equal(ls[:n][keep], lf[:n][keep]) and np.array_equal(ss[:n][keep], sf[:n][keep]), \
                (tf, name)


@pytest.mark.parametrize("market,day,short_from", [("gold", "2019-12-27", None), ("gold", "2019-12-27", "04:30"),
                                                   ("btc", "2019-07-14", "04:00")])
def test_fs_week_closes_a_week_with_a_short_or_closed_last_day_at_the_day_before(gold, btc, market, day, short_from):
    """FS's weekly row as the module docstring says (5.2). When a week's last trading day (gold's Friday 2019-12-27,
    BTC's Sunday 2019-07-14) has no bars (a holiday) or is short (270 or 240 M1 bars, merged into the next week's first
    1D bar), the week closes at the close of the day before. On the same past, the bars that close from then on read
    it as closed, where with a full last day they read the week before: a calendar look-ahead over those bars only.
    ``fs_week`` is the weekly bar FS's dashboard reads."""
    full, m1 = (gold, GOLD_M1) if market == "gold" else (btc, BTC_M1)
    d0 = TM.s_of(day)
    a = d0 if short_from is None else TM.s_of(f"{day} {short_from}")        # the day's bars from a are removed
    var = M.Context(M.TMarket2(full.symbol, without(m1, a, d0 + DAY)))
    assert (full.bars("1D").tc == d0 + DAY).any() and not (var.bars("1D").tc == d0 + DAY).any()
    for tf in F3.TIMEFRAMES:
        bf, bv = full.bars(tf), var.bars(tf)
        k = int(np.searchsorted(bf.tc, a, side="right"))                     # the bars that close by a: one past
        for f in ("t", "tc", "o", "h", "l", "c", "vol"):
            assert np.array_equal(getattr(bf, f)[:k], getattr(bv, f)[:k]), (tf, f)
        wf, wv = F3.fs_week(full, tf)[:k], F3.fs_week(var, tf)[:k]
        early = bf.tc[:k] >= d0                                               # they close at or after the day before
        assert early.any() and np.array_equal(wv - wf, early.astype(np.int64)), tf
        assert (var.bars("1W").tc[wv[early]] == d0).all()                     # the week, closed at the day's start


def test_filters_and_lines_are_cached_and_read_only(gold):
    for tf in F3.TIMEFRAMES:
        for name in F3.available(tf):
            a1 = F3.allow(gold, tf, name)
            a2 = F3.allow(gold, tf, name)
            assert a1[0] is a2[0] and a1[1] is a2[1]
            assert not a1[0].flags.writeable and not a1[1].flags.writeable
            assert a1[0] is not a1[1]
            hit = gold.get("filter3", tf, {"name": name}, lambda: pytest.fail("not in the cache"))
            assert hit[0] is a1[0]
    e = F3.ema_line(gold, "4H", 200)
    assert gold.get("filter3_line", "4H", {"line": "EMA", "n": 200, "seed": "first"}, lambda: None) is e
    v = F3.volume(gold, "4H")                  # a copy of the bars' own tick volume, which no caller can write into
    assert v is F3.volume(gold, "4H") and np.array_equal(v, gold.bars("4H").vol)
    assert not np.shares_memory(v, gold.bars("4H").vol)
    for line in (e, F3.adx_line(gold, "4H"), F3.rsi_line(gold, "4H"), F3.hma_line(gold, "4H"), v,
                 F3.volume_sma(gold, "4H"), F3.direction(gold, "4H", "PPST")):
        assert not line.flags.writeable and line.dtype == np.float64
        with pytest.raises(ValueError):
            line[0] = 0.0
    w = F3.fs_week(gold, "4H")
    assert w is F3.fs_week(gold, "4H") and w.dtype == np.int64 and not w.flags.writeable
    with pytest.raises(ValueError):
        F3.direction(gold, "4H", "AT")


# ───────────────────────────── the plan's own tables ─────────────────────────────

def plan_block(start, stop):
    text = PLAN.read_text(encoding="utf-8")
    a = text.index(start)
    return text[a:text.index(stop, a + len(start))]


def tables(block):
    """The markdown tables in ``block``: lists of rows, each a list of cells (an escaped pipe stays in its cell;
    the separator rows are left out)."""
    out, cur = [], []
    for line in block.splitlines() + [""]:
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", s[1:-1])]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                cur.append(cells)
        elif cur:
            out.append(cur)
            cur = []
    return out


def test_the_filter_ids_are_those_of_the_table_of_5_3():
    (t,) = [t for t in tables(plan_block("### 5.3 The filters", "### 5.4")) if t[0][0] == "Id"]
    ids = [i.strip() for row in t[1:] for i in row[0].split(",")]
    assert tuple(ids) == F3.FILTERS


def test_cf_and_the_c1_extras_are_those_of_5_4():
    block = " ".join(plan_block("### 5.4 The common filter set", "### 5.5").split())
    found = re.findall(r"\*\*(1H|4H|1D):\*\* ([A-Z0-9, -]+?) \((\d+)\)", block)
    assert [tf for tf, _, _ in found] == list(F3.TIMEFRAMES)
    for tf, names, count in found:
        assert tuple(n.strip() for n in names.split(",")) == F3.CF(tf) and len(F3.CF(tf)) == int(count)
    m = re.search(r"MA200 grid \(C1\): (.+?) on 1H, and (.+?) on 4H", block)
    assert m is not None
    on_1h = [n.strip() for n in re.split(r",| and ", m.group(1)) if n.strip()]
    assert tuple(on_1h) == F3.c1_extras("1H") and (m.group(2).strip(),) == F3.c1_extras("4H")


def test_every_filter_token_of_the_row_tables_of_6_is_defined():
    block = plan_block("### 6.1 ", "\n## 7.")                                   # 6.12's count table has no filter
    used = set()
    for t in tables(block):
        head = t[0]
        col = [i for i, h in enumerate(head) if h in ("Filters", "Filter")]
        if not col:
            continue
        for row in t[1:]:
            cell = row[col[0]]
            for tok in re.split(r"[,;]", cell):
                tok = re.sub(r"^(1H|4H|1D):\s*", "", tok.strip())
                if not tok:
                    continue
                if tok == "CF":
                    used.update(n for tf in F3.TIMEFRAMES for n in F3.CF(tf))
                elif tok == "as ST":
                    used.update(n for tf in F3.TIMEFRAMES for n in F3.c1_extras(tf))
                elif tok == "AG-x":
                    used.update(("AG-PPST", "AG-PMAX", "AG-ST"))
                else:
                    used.add(tok)
    used.update(re.findall(r"\bK = ([A-Z][A-Z0-9-]*)", block))                 # the video's filter of each script
    assert {"F0", "E200", "ADX20", "D50", "O50", "VOL", "HF200", "AG-ST", "FS", "FR", "ADX20GE", "D50B",
            "D50C"} <= used
    assert used <= set(F3.FILTERS), sorted(used - set(F3.FILTERS))


def test_series_of_names_the_series_of_the_warm_up_table_of_3_5():
    (t,) = [t for t in tables(plan_block("### 3.5 The warm-up rule", "### 3.6"))
            if t[0][0].startswith("Series a row or filter reads")]
    readers = {}
    for row in t[1:]:
        series, _, who = row[0].partition(": ")
        readers[series.strip()] = set(re.findall(r"[A-Za-z0-9][A-Za-z0-9-]*", who))
    assert set(F3.SERIES.values()) <= set(readers), sorted(set(F3.SERIES.values()) - set(readers))
    for tf in F3.TIMEFRAMES:
        for name in F3.available(tf):
            got = F3.series_of(name, tf)
            if name == "F0":
                assert got == ()
                continue
            ((series, rtf),) = got
            assert name in readers[series], (name, series)
            assert rtf in F3.TIMEFRAMES
    assert F3.series_of("LO", "4H") == ()
    with pytest.raises(ValueError):
        F3.series_of("F3", "4H")
    want = {("E200", "4H"): ("EMA(200)", "4H"), ("E200-4H", "1H"): ("EMA(200)", "4H"),
            ("E200-1D", "1H"): ("EMA(200)", "1D"), ("E200-1D", "4H"): ("EMA(200)", "1D"),
            ("F1", "1D"): ("SMA(200)", "1D"), ("F2-4H", "1H"): ("SMA(200)", "4H"), ("F2-1D", "4H"): ("SMA(200)", "1D"),
            ("ADX20GE", "4H"): ("ADX(14, 14)", "4H"), ("D50", "1H"): ("EMA(50) of 1D", "1D"),
            ("D50B", "4H"): ("EMA(50) of 1D", "1D"), ("D50C", "1D"): ("the slope of that EMA(50)", "1D"),
            ("STH", "1H"): ("ST (10, 3)", "4H"), ("STH", "4H"): ("ST (10, 3)", "1D"),
            ("AG-ST", "4H"): ("ST (10, 3)", "4H"), ("AG-PPST", "4H"): ("PPST", "4H"), ("AG-PMAX", "1H"): ("PMAX", "1H"),
            ("VOL", "1D"): ("SMA(20) of volume", "1D"), ("O50", "1H"): ("RSI(14)", "1H"),
            ("HF200", "4H"): ("HMA(200)", "4H"), ("FS", "4H"): ("study 2's dashboard", "4H"),
            ("FR", "1H"): ("study 2's ribbon", "4H"), ("FR", "4H"): ("study 2's ribbon", "1D"),
            ("FR", "1D"): ("study 2's ribbon", "1D")}
    for (name, tf), pair in want.items():
        assert F3.series_of(name, tf) == (pair,), (name, tf)
